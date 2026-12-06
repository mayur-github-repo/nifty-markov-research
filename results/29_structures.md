# Step 29 - which instrument for turn-of-month: seven structures on the same 136 events

Terms are explained in plain words in GLOSSARY.md (project root).

## What this file decides

File 17 showed that buying the NIFTY index two sessions before month end and selling it three sessions into the new month made money out of
sample. It measured that on the SPOT index - the index number itself - which a retail trader cannot buy. This file asks the only question
left on that row: which tradeable instrument to use.

Seven structures are priced on exactly the same events, with the same entry and exit dates. Nothing about the rule is re-tested or re-tuned
here. If a structure looks better than the spot baseline it is because of leverage, carry or option shape, not because the rule changed.

Plain words for the three things being traded. SPOT is the index level. A FUTURE is a contract to buy the index later at a price agreed now;
you post a deposit called MARGIN instead of the whole value, and the contract costs you interest, called CARRY. An OPTION is the right
(call) or the obligation-if-exercised (put) to trade at a fixed STRIKE price; its price is the PREMIUM, and IMPLIED VOLATILITY is the amount
of future movement that price implies.

## The seven structures

- **1 spot** - spot index, long (the backtest baseline; not directly tradeable)

- **2 futures** - front-month futures, long; carry charged

- **3 ATM call** - long call, strike = nearest 50 to spot

- **4 deep ITM call** - long call, strike = nearest 50 to 0.90 x spot

- **5 short ATM put** - short put, strike = nearest 50 to spot

- **6 short 5% put** - short put, strike = nearest 50 to 0.95 x spot

- **7 bull call spread** - long ATM call, short call at nearest 50 to 1.02 x spot



ATM means at the money: the strike nearest today's index level. OTM means out of the money: a strike the index has to move toward before the
option is worth anything at expiry. ITM means in the money: a strike the index has already passed, so the option already has real value and
behaves almost like the index itself.

## The pricing, cost and capital assumptions

A row is one assumption used by the pricing code. 'value' is what was set, 'why / source' says where it came from and whether it is a fact
or an assumption. All of these were fixed before the run and none is fitted to the data.

- assumption: the quantity being fixed.

- value: the number used (units are given inside the cell).

- why / source: where the number comes from; 'ASSUMPTION' means it is a judgement, not a quoted number.

| assumption          | value                                                 | why / source                                                                                     |
|:--------------------|:------------------------------------------------------|:-------------------------------------------------------------------------------------------------|
| option model        | Black-Scholes, European                               | same model as file 30; NIFTY index options are European                                          |
| interest rate r     | 6.5% a year                                           | task spec; same rate file 17 used for carry                                                      |
| dividend yield q    | 1.2% a year                                           | task spec; same value file 30 used                                                               |
| volatility sigma    | that day's India VIX / 100                            | data/INDIA VIX_yahoo_daily.csv (^INDIAVIX), 4,539 prints 2008-03-03 to 2026-09-10                |
| strike grid         | nearest 50 points                                     | NSE lists NIFTY strikes on a 50-point grid                                                       |
| contract held       | first monthly expiry AFTER the exit date              | row 17's instrument line: roll if the front month expires inside the window                      |
| expiry day          | last Thursday to Aug-2025, last Tuesday from Sep-2025 | NSE circular NSE/FAOP/68747, 25 Jun 2025 (features-that-work.md row 3)                           |
| index cost          | 0.05% per side = 0.10% per event                      | the project's cost gate, unchanged since file 1                                                  |
| option cost         | 1.5% of each leg's entry premium, round trip          | the number file 33 used                                                                          |
| futures carry       | 6.5% x calendar days / 365                            | file 17's carry column, unchanged                                                                |
| lot size            | 75 index units                                        | NSE lot 25 -> 75 for contracts from 21 Nov 2024 (SEBI Rs 15 lakh minimum); web-sourced, validate |
| futures margin      | 13% of contract value                                 | ASSUMPTION: SPAN + exposure on index futures is roughly 12-15%; 13% is the middle                |
| short-option margin | 13% of contract value                                 | ASSUMPTION: SPAN for a short index option sits near the futures margin; not a SPAN run           |
| long-option capital | the premium paid                                      | you cannot lose more than it                                                                     |
| spread capital      | the net debit paid                                    | a debit spread's maximum loss                                                                    |

What this table says: every number that turns an index move into rupees is written down here, and the two that are judgement calls - both
margins - are labelled ASSUMPTION.

Worth noticing: one lot of 75 is used for every event from 2000 to 2026, which is not what history looked like; it makes the rupee columns
comparable, and both ranking tables are unchanged by it because every rupee figure scales by the same factor.

## Data, calendar and what had to be dropped

Spot closes: data/NIFTY 50_day.csv, 8,720 rows 1990-07-03 to 2026-05-19 (NSE's official close, a 30-minute average of the last half hour).
Events: 430 in the whole file, 180 in-sample (2000-01-01 to the day before 2015-01-01), 136 out-of-sample (2015-01-01 on), of which 28 fall
since 2024-01-01.

Expiry calendar: 430 monthly expiries built from the file's own trading rows. Of the 136 out-of-sample events, 8 use the last-Tuesday rule
(Sep-2025 onward), 127 use the last-Thursday rule and 1 need an expiry that falls past the end of the data file, so they have no option
rows.

Rolling: for 98 of the 136 out-of-sample events the naive front month would have expired on or before the exit date. Because the contract
here is always the first expiry strictly after the exit, those events simply start in the next month's contract; no position is ever rolled
mid-trade and none is closed early at expiry.

Days to expiry at entry, out-of-sample: minimum 24, mean 30.6, maximum 36 calendar days. That matters: India VIX is a 30-day implied
volatility, so it is being used at close to its own horizon rather than stretched to a one-day option as in file 30.

India VIX coverage: the series starts 2008-03-03. Out of sample, 133 of 136 events have a print on BOTH the entry and the exit date AND a
known expiry; 3 do not and are dropped from the five option rows (0 before the VIX series starts, 1 needing an expiry beyond the end of the
file, the rest single missing VIX prints). In sample, 79 of 180 events have both prints, because the VIX did not exist before March 2008.

Spot and futures are shown on every out-of-sample event, so they line up with file 17. The two ranking tables at the end are run on the
smaller common set, so that every structure there is scored on identical events.

## Self-check: does the spot row still reproduce file 17?

File 17 reported, out of sample: gross +0.499%, net +0.399%, net after futures carry +0.266% per event, over 136 events. This file,
rebuilding the events from the same file and the same rule, gets gross +0.499%, net +0.399%, net after carry +0.266% over 136 events. The
event list is the same one; nothing was re-derived.

## Out-of-sample results, 2015-01-01 onward (the verdict)

A row is one structure, traded once per turn-of-month event, one lot each time, over the out-of-sample period. Spot and futures use all 136
events; the option rows use the 133 that could be priced.

- n: how many events the row rests on (a count).

- capital Rs: the average money you had to put up per event: full value for spot, margin for futures and short puts, premium for long
options, net debit for the spread (rupees).

- mean Rs: the average profit per event after that structure's own costs, for one lot (rupees).

- median Rs: the middle event when all are sorted; half above, half below; not moved by one huge event (rupees).

- mean % cap: the average of (profit divided by that event's capital), so profit per rupee actually tied up (percent).

- median % cap: the middle value of the same quantity (percent).

- win k/n: how many events made money, written k out of n, with the percentage in brackets.

- t Rs: the t-stat of the rupee profit: the average divided by how much the average itself would wobble if history were re-run with
different luck. Above 2 is hard to get by luck alone (no unit).

- t % cap: the same t-stat computed on profit per rupee of capital instead of on rupees (no unit). The two differ because the index level
tripled over the period, so the rupee series gives the recent events far more weight. The percent version is the one that matches file 17:
its spot row is file 17's t of +2.11.

| structure          |   n |   capital Rs |   mean Rs |   median Rs |   mean % cap |   median % cap | win k/n        |   t Rs |   t % cap |
|:-------------------|----:|-------------:|----------:|------------:|-------------:|---------------:|:---------------|-------:|----------:|
| 1 spot             | 136 |    1,111,650 |    +3,805 |      +3,723 |        0.400 |          0.360 | 73/136 (53.7%) |  1.840 |     2.110 |
| 2 futures          | 136 |      144,515 |    +2,327 |      +2,392 |        2.050 |          1.810 | 69/136 (50.7%) |  1.120 |     1.410 |
| 3 ATM call         | 133 |       23,234 |    +1,045 |        -612 |        5.460 |         -2.080 | 63/133 (47.4%) |  0.890 |     1.080 |
| 4 deep ITM call    | 133 |      115,523 |    +1,881 |      +1,841 |        2.130 |          1.310 | 67/133 (50.4%) |  0.910 |     1.180 |
| 5 short ATM put    | 133 |      143,766 |    +2,100 |      +3,693 |        1.700 |          3.060 | 85/133 (63.9%) |  1.930 |     2.290 |
| 6 short 5% put     | 133 |      143,766 |      +771 |        +809 |        0.670 |          0.600 | 98/133 (73.7%) |  2.040 |     2.230 |
| 7 bull call spread | 133 |        9,653 |      +182 |        -205 |        2.210 |         -1.750 | 66/133 (49.6%) |  0.490 |     0.610 |

What this table says: all seven structures had a positive average event, but only the short 5% put clears a t-stat of 2 on rupees, and the
two structures whose MEDIAN event is negative - the ATM call and the bull call spread - are the ones that lose small most months and need a
few big months to pay.

Worth noticing: futures have a lower win rate than spot (50.7% against 53.7%) on identical events. That is the carry: a 0.13% financing drag
turns the smallest winning events into losing ones.

A row is the same structure as the table above; these columns are about what went wrong rather than what went right.

- n: how many events the row rests on (a count).

- worst Rs: the single worst event for one lot (rupees).

- worst % cap: that same worst event as a percent of the capital put up for it (percent).

- max DD Rs: drawdown: the largest fall from a high point to a later low point in the running rupee total, adding up one lot per event
without reinvesting (rupees, always negative or zero).

- total Rs: every event's profit added up over the whole period (rupees).

- entry delta: how much of one index unit the structure is really long at entry: 1.00 is the full index, 0.50 is half (no unit). It is the
honest measure of how much of the spot move each structure can capture.

| structure          |   n |   worst Rs |   worst % cap |   max DD Rs |   total Rs |   entry delta |
|:-------------------|----:|-----------:|--------------:|------------:|-----------:|--------------:|
| 1 spot             | 136 |    -92,075 |        -4.700 |    -239,314 |   +517,498 |         1.000 |
| 2 futures          | 136 |    -94,876 |       -37.100 |    -292,043 |   +316,428 |         1.000 |
| 3 ATM call         | 133 |    -30,450 |       -91.700 |    -150,943 |   +138,967 |         0.550 |
| 4 deep ITM call    | 133 |    -93,565 |       -45.600 |    -294,960 |   +250,200 |         0.980 |
| 5 short ATM put    | 133 |    -62,728 |       -24.500 |    -116,703 |   +279,362 |         0.450 |
| 6 short 5% put     | 133 |    -19,426 |        -9.200 |     -38,322 |   +102,556 |         0.110 |
| 7 bull call spread | 133 |    -15,464 |       -89.400 |     -51,893 |    +24,167 |         0.170 |

What this table says: the structures with the best profit per rupee are also the ones with the worst single losses, because both come from
the same thing - putting up less money for the same index exposure.

## In-sample 2000-01-01 to 2015-01-01 (FLATTERING - shape only, not evidence)

In-sample means the years the rule was chosen on. Numbers here are flattering by construction and no decision uses them. They are shown only
to see whether the ordering of the structures is the same when the underlying rule is stronger.

A row is one structure over the in-sample events. The columns mean exactly what they meant in the table above.

| structure          |   n |   capital Rs |   mean Rs |   median Rs |   mean % cap |   median % cap | win k/n         |   t Rs |   t % cap |
|:-------------------|----:|-------------:|----------:|------------:|-------------:|---------------:|:----------------|-------:|----------:|
| 1 spot             | 180 |      273,243 |    +2,356 |      +2,572 |        0.980 |          1.310 | 121/180 (67.2%) |  3.420 |     3.880 |
| 2 futures          | 180 |       35,522 |    +1,992 |      +2,144 |        6.540 |          9.120 | 121/180 (67.2%) |  2.900 |     3.360 |
| 3 ATM call         |  79 |       11,689 |      +811 |        +649 |        6.910 |          6.710 | 47/79 (59.5%)   |  1.300 |     1.290 |
| 4 deep ITM call    |  79 |       43,241 |    +1,983 |      +3,981 |        4.220 |          8.280 | 53/79 (67.1%)   |  1.740 |     1.480 |
| 5 short ATM put    |  79 |       52,986 |    +1,673 |      +3,197 |        3.260 |          6.170 | 55/79 (69.6%)   |  2.410 |     2.140 |
| 6 short 5% put     |  79 |       52,986 |      +719 |        +854 |        1.550 |          1.430 | 56/79 (70.9%)   |  1.870 |     1.700 |
| 7 bull call spread |  79 |        3,620 |      +142 |        +407 |        2.330 |         11.790 | 49/79 (62.0%)   |  0.900 |     0.540 |

What this table says: in-sample the spot rule made about two and a half times what it made out of sample, and every structure is
correspondingly larger, but the ordering by profit per rupee is broadly the same.

Worth noticing: the option rows rest on far fewer events here, because India VIX only starts in March 2008 and the in-sample window begins
in 2000.

## The recent window: events since 2024-01-01

This is the window the registry flagged: the 28 events since 2024-01-01 averaged -0.26% net on spot, so the rule has not been working
lately. The question here is whether any structure survives a flat-to-down stretch better than simply being long.

A row is one structure over those recent events only. Columns are as before.

| structure          |   n |   capital Rs |   mean Rs |   median Rs |   mean % cap |   median % cap | win k/n       |   t Rs |   t % cap |
|:-------------------|----:|-------------:|----------:|------------:|-------------:|---------------:|:--------------|-------:|----------:|
| 1 spot             |  28 |    1,815,905 |    -5,323 |        -802 |       -0.260 |         -0.040 | 14/28 (50.0%) | -0.910 |    -0.830 |
| 2 futures          |  28 |      236,068 |    -7,780 |      -3,619 |       -3.030 |         -1.570 | 11/28 (39.3%) | -1.330 |    -1.260 |
| 3 ATM call         |  27 |       34,427 |    -4,854 |      -7,390 |      -12.080 |        -22.230 | 11/27 (40.7%) | -1.870 |    -1.580 |
| 4 deep ITM call    |  27 |      188,572 |    -9,106 |      -4,579 |       -4.480 |         -2.370 | 10/27 (37.0%) | -1.550 |    -1.480 |
| 5 short ATM put    |  27 |      236,146 |    -2,606 |      +2,701 |       -0.920 |          1.120 | 15/27 (55.6%) | -0.690 |    -0.590 |
| 6 short 5% put     |  27 |      236,146 |      -788 |        +705 |       -0.280 |          0.300 | 18/27 (66.7%) | -0.660 |    -0.570 |
| 7 bull call spread |  27 |       15,899 |    -1,508 |      -1,618 |       -8.940 |         -9.740 | 10/27 (37.0%) | -1.320 |    -1.280 |

What this table says: since 2024 every one of the seven structures has a negative average event, so no instrument rescues a rule that is not
working.

Worth noticing: the two short puts are the only rows whose MEDIAN event is still positive (+1.12% and +0.30% of margin), with win rates of
15/27 (55.6%) and 18/27 (66.7%). They win most events and give the average back in a few, which is what selling insurance looks like.

| structure          |   n |   worst Rs |   worst % cap |   max DD Rs |   total Rs |   entry delta |
|:-------------------|----:|-----------:|--------------:|------------:|-----------:|--------------:|
| 1 spot             |  28 |    -92,075 |        -4.700 |    -239,314 |   -149,035 |         1.000 |
| 2 futures          |  28 |    -94,876 |       -37.100 |    -292,043 |   -217,839 |         1.000 |
| 3 ATM call         |  27 |    -30,450 |       -87.100 |    -150,943 |   -131,053 |         0.550 |
| 4 deep ITM call    |  27 |    -93,565 |       -45.600 |    -294,960 |   -245,851 |         0.990 |
| 5 short ATM put    |  27 |    -62,728 |       -24.500 |    -116,703 |    -70,351 |         0.450 |
| 6 short 5% put     |  27 |    -19,426 |        -7.600 |     -38,322 |    -21,276 |         0.080 |
| 7 bull call spread |  27 |    -15,464 |       -85.200 |     -51,893 |    -40,716 |         0.190 |

What this table says: every structure's worst single event and worst drawdown of the whole out-of-sample period happened inside this
28-event window - the numbers here are identical to the 136-event table above.

## Control: the same seven structures away from the turn of month

A structure can make money for two different reasons: because the turn-of-month rule works, or because the structure itself carries a return
on any five days. Selling a put earns a premium every time, turn of month or not. This table separates the two by running the identical
seven structures on every 5-session block in the same years whose held days touch no turn-of-month window at all: 1,450 control blocks
against 136 events.

A row is one structure over those control blocks. Columns are as before.

| structure          |    n |   capital Rs |   mean Rs |   median Rs |   mean % cap |   median % cap | win k/n           |   t Rs |   t % cap |
|:-------------------|-----:|-------------:|----------:|------------:|-------------:|---------------:|:------------------|-------:|----------:|
| 1 spot             | 1450 |    1,112,420 |      -343 |      +1,084 |       -0.020 |          0.110 | 761/1450 (52.5%)  | -0.540 |    -0.370 |
| 2 futures          | 1450 |      144,615 |    -1,800 |        -164 |       -1.180 |         -0.140 | 717/1450 (49.4%)  | -2.820 |    -2.550 |
| 3 ATM call         | 1422 |       16,413 |    -1,329 |      -3,155 |       -8.930 |        -23.460 | 548/1422 (38.5%)  | -4.060 |    -4.510 |
| 4 deep ITM call    | 1422 |      113,472 |    -1,702 |        -465 |       -1.360 |         -0.410 | 699/1422 (49.2%)  | -2.780 |    -2.530 |
| 5 short ATM put    | 1422 |      144,107 |      +512 |      +3,883 |        0.390 |          3.070 | 934/1422 (65.7%)  |  1.370 |     1.330 |
| 6 short 5% put     | 1422 |      144,107 |      -203 |        +266 |       -0.220 |          0.190 | 1161/1422 (81.6%) | -1.240 |    -1.370 |
| 7 bull call spread | 1422 |        8,819 |      -446 |        -682 |       -4.730 |         -9.460 | 644/1422 (45.3%)  | -2.910 |    -2.860 |

What this table says: away from the turn of month the spot index made essentially nothing over five days (-0.02% per block), only the short
ATM put has a positive average, and every leveraged long structure loses.

Worth noticing: these blocks start on almost every eligible day, so they overlap each other heavily. Read their averages, not their t-stats:
overlapping blocks are not independent tries and their t-stats are too large.

A row is one structure. This table subtracts the control from the event, which is the part of the profit that the turn-of-month rule is
actually responsible for.

- event mean % cap: average profit per turn-of-month event, per rupee of capital (percent).

- control mean % cap: the same for the 5-session blocks away from the turn of month (percent).

- difference: event minus control, in percentage points. This is the calendar's own contribution (percentage points).

- control win k/n: how many control blocks made money, k out of n.

| structure          |   event mean % cap |   control mean % cap |   difference | control win k/n   |
|:-------------------|-------------------:|---------------------:|-------------:|:------------------|
| 1 spot             |              0.410 |               -0.020 |        0.430 | 761/1450 (52.5%)  |
| 2 futures          |              2.140 |               -1.180 |        3.320 | 717/1450 (49.4%)  |
| 3 ATM call         |              5.460 |               -8.930 |       14.390 | 548/1422 (38.5%)  |
| 4 deep ITM call    |              2.130 |               -1.360 |        3.490 | 699/1422 (49.2%)  |
| 5 short ATM put    |              1.700 |                0.390 |        1.320 | 934/1422 (65.7%)  |
| 6 short 5% put     |              0.670 |               -0.220 |        0.890 | 1161/1422 (81.6%) |
| 7 bull call spread |              2.210 |               -4.730 |        6.940 | 644/1422 (45.3%)  |

What this table says: every structure beats its own control, so the calendar adds something on top of whatever each structure earns anyway;
for futures the control is negative, so all of their profit and more is the calendar effect.

Worth noticing: the short ATM put is the one structure that already earns +0.39% of margin on an ordinary five-day block, so about 23% of
its turn-of-month profit is premium it would have collected on any five days.

## Ranking 1: profit per rupee of capital (common events only)

A row is one structure, scored on the 133 out-of-sample events where every structure could be priced, so the comparison is like-for-like.
Sorted best first by mean % cap.

- rank: position in this ordering (1 is best).

- mean % cap: average profit per event as a percent of the capital that event tied up (percent).

- mean Rs: average profit per event for one lot (rupees).

- capital Rs: average capital tied up per event (rupees).

- win k/n: events that made money, k out of n.

- t: t-stat of the rupee profit; above 2 is hard to get by luck (no unit).

|   rank | structure          |   mean % cap |   mean Rs |   capital Rs | win k/n        |     t |
|-------:|:-------------------|-------------:|----------:|-------------:|:---------------|------:|
|      1 | 3 ATM call         |        5.460 |    +1,045 |       23,234 | 63/133 (47.4%) | 0.890 |
|      2 | 7 bull call spread |        2.210 |      +182 |        9,653 | 66/133 (49.6%) | 0.490 |
|      3 | 2 futures          |        2.140 |    +2,390 |      143,766 | 68/133 (51.1%) | 1.130 |
|      4 | 4 deep ITM call    |        2.130 |    +1,881 |      115,523 | 67/133 (50.4%) | 0.910 |
|      5 | 5 short ATM put    |        1.700 |    +2,100 |      143,766 | 85/133 (63.9%) | 1.930 |
|      6 | 6 short 5% put     |        0.670 |      +771 |      143,766 | 98/133 (73.7%) | 2.040 |
|      7 | 1 spot             |        0.410 |    +3,861 |    1,105,893 | 71/133 (53.4%) | 1.840 |

What this table says: ranked by profit per rupee tied up, the structures with the smallest denominator win, and the spot index - the only
one that needs the whole contract value in cash - comes last.

Worth noticing: the top row is the weakest bet on the page. The ATM call's +5.46% per rupee rests on an average capital of only Rs 23,234,
its middle event is -2.08%, it won 63/133 (47.4%), and its t-stat is +0.89, which is indistinguishable from luck. A big ratio on a tiny
denominator is not the same as a reliable profit.

## Ranking 2: worst single event (common events only)

A row is one structure over the same 133 events, sorted by the least damaging worst case first.

- rank: position in this ordering (1 is the safest worst case, measured in rupees).

- worst Rs: the single worst event for one lot (rupees).

- worst % cap: that worst event as a percent of the capital put up for it (percent).

- max DD Rs: the largest peak-to-trough fall of the running rupee total (rupees).

- capital Rs: average capital tied up per event (rupees).

- delta: how much of one index unit the structure is long at entry (no unit).

|   rank | structure          |   worst Rs |   worst % cap |   max DD Rs |   capital Rs |   delta |
|-------:|:-------------------|-----------:|--------------:|------------:|-------------:|--------:|
|      1 | 7 bull call spread |    -15,464 |       -89.400 |     -51,893 |        9,653 |   0.170 |
|      2 | 6 short 5% put     |    -19,426 |        -9.200 |     -38,322 |      143,766 |   0.110 |
|      3 | 3 ATM call         |    -30,450 |       -91.700 |    -150,943 |       23,234 |   0.550 |
|      4 | 5 short ATM put    |    -62,728 |       -24.500 |    -116,703 |      143,766 |   0.450 |
|      5 | 1 spot             |    -92,075 |        -4.700 |    -239,314 |    1,105,893 |   1.000 |
|      6 | 4 deep ITM call    |    -93,565 |       -45.600 |    -294,960 |      115,523 |   0.980 |
|      7 | 2 futures          |    -94,876 |       -37.100 |    -292,043 |      143,766 |   1.000 |

What this table says: the ordering is close to the reverse of the first ranking, which is the whole trade-off in one line: less capital per
unit of index exposure means a bigger loss when the index falls.

## How much of the spot edge each structure keeps

A row is one structure on the same 133 events. The spot row is the yardstick: it made +3,861 per event for one lot, after its own cost.

- mean Rs: average profit per event for one lot (rupees).

- share of spot profit: mean Rs divided by the spot row's mean Rs, as a percentage. Above 100% means the structure banked more rupees per
lot than simply holding the index; below 100% means it gave some of the move away (percent).

- entry delta: how much of one index unit the structure is long at entry (no unit). A structure whose delta is 0.5 can only capture about
half of the index move, before anything else happens.

- capital Rs: the money that had to be put up for it (rupees).

| structure          |   mean Rs | share of spot profit   |   entry delta |   capital Rs |
|:-------------------|----------:|:-----------------------|--------------:|-------------:|
| 1 spot             |    +3,861 | +100%                  |         1.000 |    1,105,893 |
| 2 futures          |    +2,390 | +62%                   |         1.000 |      143,766 |
| 3 ATM call         |    +1,045 | +27%                   |         0.550 |       23,234 |
| 4 deep ITM call    |    +1,881 | +49%                   |         0.980 |      115,523 |
| 5 short ATM put    |    +2,100 | +54%                   |         0.450 |      143,766 |
| 6 short 5% put     |      +771 | +20%                   |         0.110 |      143,766 |
| 7 bull call spread |      +182 | +5%                    |         0.170 |        9,653 |

What this table says: futures are the only structure that carries the full index exposure, yet they still bank just 62% of the spot rupees,
because the financing carry takes the rest.

Worth noticing: the short ATM put keeps 54% of the spot rupees on a delta of only +0.45, so much of its profit does not come from following
the index at all; the 5% put keeps 20% on a delta of +0.11, which is almost pure premium.

## Recommendation: which instrument to use for turn-of-month



Use NIFTY front-month futures: on the same 13% margin they made the most rupees per event (+2,390 against +2,100 for the short ATM put and
+1,881 for the deep in-the-money call), they carry the full index move at a delta of +1.00, and they are the one structure whose profit is
essentially all calendar - the identical trade away from the turn of month returns -1.18% of margin.

The trade-off is drawdown: the futures' worst single event was -94,876 and their worst peak-to-trough fall -292,043, against -62,728 and
-116,703 for the short ATM put, which won 85/133 (63.9%) of its events instead of 68/133 (51.1%) - so if sitting through the fall is the
binding constraint, sell the at-the-money put and accept about 12% less profit.

Ignore the top of the profit-per-rupee ranking: the ATM call's +5.46% per rupee comes from an average capital of only Rs 23,234, its middle
event is -2.08%, its t-stat is +0.89, and it loses 8.93% of the premium on an ordinary five-day block - a lottery ticket, not an instrument.

In plain money terms futures keep 62% of the spot rupees, the short ATM put 54%, the deep in-the-money call 49% and the 5% put 20%; and none
of them is worth putting money behind until the rule starts working again, because all seven are negative over the 28 events since
2024-01-01.

## The three things to take away



1. Trade the turn-of-month rule with front-month futures: they keep the whole index move, need only the margin, and their profit is the
calendar rather than anything the structure earns on its own.

2. Any structure that looks better per rupee of capital is only putting up less money for the same exposure, and it pays for that in the
worst single event; the ranking by profit per rupee is almost exactly the reverse of the ranking by worst case.

3. The instrument question is now settled, but the rule itself is not working: all seven structures lose over the 28 events since 2024, so
this is a decision about how to trade it if and when it returns, not a reason to start.
