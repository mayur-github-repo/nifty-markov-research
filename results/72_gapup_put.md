Is it working? NO. On BANKNIFTY, data never read for this state, the 09:20 gap-up short hit its target first on 53.9% of 191 trades, +0.26 luck-wobbles from the 53% it needed; more than +2 were needed.

Money, reported only: BANKNIFTY's at-the-money put on real prices, 2020-01 to 2024-10, lost Rs 740 a month after cost
at the risk-managed size of 68 lots of 15 on the test capital, with a worst losing run of Rs 199,004.

New to the words? GLOSSARY.md explains the statistics. The terms this report adds are explained where they first
appear.

# Row 72 - the 09:20 gap-up put, retested on data it never saw

Written by 72_gapup_put.py on 2026-10-15 07:01 IST.

The idea. On a day that opens above yesterday's last price (a gap up), wait for 09:20-09:29. If the index is still at
or above the day's first price, and the day's high so far came before its low so far, sell the index short. The trade
is 1:1: it wins if the index falls 0.10% first (the target) and loses if it rises 0.10% first (the stop). In practice
it is bought as the at-the-money put.

Why it was tested again. On NIFTY 2015-2026 (row 71) the target came first 55.3% of the time in 2015-19 and 59.5% in
2020-26. But row 71 looked at 88 such lines, and about 5 would look that good by luck alone. So row 72 asked a
different index, BANKNIFTY, which was never read for this state.

What happened. It did not hold up. The bought put needs the target first on more than 53% of trades just to break even
after cost and time decay (the break-even share, row 71: 52.9%). BANKNIFTY gave 53.9% on 191 trades, which is +0.26
luck-wobbles from 53%. A luck-wobble is how far the share would move by chance alone; more than 2 above 53% was
needed. Its 95% range, 46.8% to 60.8%, also holds a plain coin flip's 50%.

## The registered test, roadmap row 72 (verbatim)

Written on 2026-10-03, before any BANKNIFTY minute was read for this state. Printed exactly as registered;
research/roadmap.md holds the same words at this run.

```
| 72 | THE 09:20 GAP-UP PUT, retested (the one state in row 71's probability table that held up: 55.3% of 114 on
  2015-19, 59.5% of 126 on 2020-26, about what 88 rows give by luck; registered 2026-10-03 at the owner's request,
  before any fresh data was read for it) | row 71's state and trade exactly: on a day whose first 09:15 open is above
  the previous session's last minute close, at the first minute from 09:20 to 09:29 whose close is at or above the
  day's first open and whose high so far was reached before its low so far (the same bar for both: no trade), sell the
  index short 1:1 at 0.10% (target 0.10% below that close, stop 0.10% above; the first later minute touching a level
  decides, a minute touching both is the stop; 50 minutes or 15:15, whichever first, else a timeout), bought as the
  at-the-money put | GRADED: (A) BANKNIFTY's index minutes 2015-01-09 to 2026-05-14 (data/NIFTY BANK_minute.csv, never
  read for this state), and (B) NIFTY index minutes from before 2015-01-09 from any free source found and validated
  against data/NIFTY 50_day.csv, chosen on coverage and validation only before any 09:20-09:29 outcome is read; if (B)
  is not found, (A) alone. REPORTED, not graded: BANKNIFTY's put on real prices 2020-01 to 2024-10
  (data/options/kaggle_ayushsacri/banknifty_options/) at its measured half-spread of Rs 0.225 (row 64); and NIFTY's
  untouched recent minutes (2026-05-15 to 2026-07-24 from the Dhan file's spot and options; 2026-09-22 on from
  data/NIFTY 50_1min_forward.csv) as a running tally | the fresh data decides; row 71's 2015-2026 NIFTY minutes are
  spent | the money line at the measured spreads (costs.option_round_trip plus the half-spread at entry and exit) | on
  the pooled fresh trades, the share whose target came first is above 53%, the bought put's break-even at this size
  and time (row 71: 52.9%), with a luck-wobble above 2 computed by whole days; at least 100 trades | not run |
  PROPOSED |
```

## What was done and what was not

- Done: the tie-out. Row 71's own code, re-run here from the raw NIFTY minutes, gives row 71's counts exactly.
- Done: part (A), BANKNIFTY 2015-01-09 to 2026-05-14, with row 71's code for the state and the 1:1 outcome.
- Not done: part (B), NIFTY minutes from before 2015 from a free source. It was not searched for, because this run
  was instructed not to search or download, so it is recorded as not found in the time available.
  Row 72 allows this: if (B) is not found, (A) alone decides.
- Done: reported only, BANKNIFTY's put on real prices, 2020-01 to 2024-10.
- Done: reported only, the NIFTY tally from data/NIFTY 50_1min_forward.csv (2026-09-22 on).
- Not done: reported only, the NIFTY tally from the Dhan file, 2026-05-15 to 2026-07-24. Not read in the time available.
- File names: this run writes 72_gapup_put.py, results/72_gapup_put.md and results/72_trades.csv, not the brief's 72_gapup_put_retest names.

## Step 1: the tie-out with row 71 (NIFTY, already spent)

Each row is one half of NIFTY 2015-2026, the data row 71 used. It checks that this file's state and outcome are row
71's before any new data is read.

- sample: which index and which years
- row 71 trades: trades row 71 printed for this state (results/71_colab_probability.md)
- row 71 share: the share whose target came first, as row 71 printed it, in %
- this run trades: trades this file finds with row 71's code, rebuilt from data/NIFTY 50_minute.csv
- this run share: the share whose target came first in this run, in %
- same: yes if both the trades and the target-first count match exactly

| sample                         |   row 71 trades |   row 71 share |   this run trades |   this run share |   same |
|:-------------------------------|----------------:|---------------:|------------------:|-----------------:|-------:|
| NIFTY 2015-01-09 to 2019-12-31 |             114 |          55.3% |               114 |            55.3% |    yes |
| NIFTY 2020-01-01 to 2026-05-14 |             126 |          59.5% |               126 |            59.5% |    yes |

What this table says: this file's state and trade are exactly row 71's, so the BANKNIFTY result below tests the same
thing.

## Step 2: the graded result, BANKNIFTY 2015-01-09 to 2026-05-14

The first row is the graded test: every BANKNIFTY day in 2015-01-09 to 2026-05-14 that had the state. The next rows
split it into row 71's two halves, for comparison only.

- sample: which index and which years
- trades: how many days had the state and so one short trade (one a day at most)
- target first: trades whose 0.10% target below the entry was touched before the 0.10% stop above it
- target-first share: target first / trades, in %; timeouts count as not target first
- 95% range: the range the true share probably sits in, given luck (a Wilson 95% range), in %
- stop first: trades stopped out, including a minute touching both levels (counted as the stop)
- timeouts: trades where neither level was touched within 50 minutes (or by 15:15)
- luck-wobbles above 53%: (share - 53%) divided by the luck-wobble of the share, computed by whole days; above 2 is needed
- passes the gate: yes only with at least 100 trades, a share above 53% and more than 2 luck-wobbles above 53%

| sample                             |   trades |   target first |   target-first share |      95% range |   stop first |   timeouts |   luck-wobbles above 53% |   passes the gate |
|:-----------------------------------|---------:|---------------:|---------------------:|---------------:|-------------:|-----------:|-------------------------:|------------------:|
| BANKNIFTY 2015-2026 (graded)       |      191 |            103 |                53.9% | 46.8% to 60.8% |           87 |          1 |                    +0.26 |                no |
| BANKNIFTY 2015-01-09 to 2019-12-31 |       95 |             50 |                52.6% | 42.7% to 62.4% |           45 |          0 |                    -0.07 |        not graded |
| BANKNIFTY 2020-01-01 to 2026-05-14 |       96 |             53 |                55.2% | 45.3% to 64.8% |           42 |          1 |                    +0.43 |        not graded |

What this table says: BANKNIFTY's target came first on 53.9% of 191 trades, not clearing the registered bar of more
than 2 luck-wobbles above 53%.

Worth noticing: both BANKNIFTY halves, 52.6% and 55.2%, sit below NIFTY's 55.3% and 59.5%. That fits a line that
looked good on NIFTY partly by luck.

The gate in words. Row 72 asked for at least 100 trades, a target-first share above 53%, and that share more than 2
luck-wobbles above 53%. BANKNIFTY had 191 trades and a share of 53.9%, +0.26 luck-wobbles from 53%. So it fails.

Read the other way, against a plain coin flip (50%) instead of 53%, the share is +1.09 luck-wobbles up: still under 2,
so the verdict does not depend on which bar is used.

Part (B) was not found, so this BANKNIFTY line is the whole of the pooled graded sample.

## When it worked: BANKNIFTY by year

Each row is one calendar year of the graded BANKNIFTY trades; the last row is everything since 2024. Not graded: years
are too small to judge alone.

- year: calendar year (2015 starts on 2015-01-09; 2026 ends on 2026-05-14)
- trades: how many days had the state and so one short trade (one a day at most)
- target first: trades whose 0.10% target below the entry was touched before the 0.10% stop above it
- target-first share: target first / trades, in %; timeouts count as not target first
- 95% range: the range the true share probably sits in, given luck (a Wilson 95% range), in %
- stop first: trades stopped out, including a minute touching both levels (counted as the stop)
- timeouts: trades where neither level was touched within 50 minutes (or by 15:15)
- luck-wobbles above 53%: (share - 53%) divided by the luck-wobble of the share, computed by whole days; above 2 is needed

| year             |   trades |   target first |   target-first share |      95% range |   stop first |   timeouts |   luck-wobbles above 53% |
|:-----------------|---------:|---------------:|---------------------:|---------------:|-------------:|-----------:|-------------------------:|
| 2015             |       17 |             10 |                58.8% | 36.0% to 78.4% |            7 |          0 |                    +0.47 |
| 2016             |       16 |              7 |                43.8% | 23.1% to 66.8% |            9 |          0 |                    -0.72 |
| 2017             |       32 |             18 |                56.2% | 39.3% to 71.8% |           14 |          0 |                    +0.36 |
| 2018             |       12 |              6 |                50.0% | 25.4% to 74.6% |            6 |          0 |                    -0.20 |
| 2019             |       18 |              9 |                50.0% | 29.0% to 71.0% |            9 |          0 |                    -0.25 |
| 2020             |       16 |              8 |                50.0% | 28.0% to 72.0% |            8 |          0 |                    -0.23 |
| 2021             |       15 |             10 |                66.7% | 41.7% to 84.8% |            5 |          0 |                    +1.08 |
| 2022             |       24 |             11 |                45.8% | 27.9% to 64.9% |           13 |          0 |                    -0.69 |
| 2023             |        9 |              7 |                77.8% | 45.3% to 93.7% |            1 |          1 |                    +1.69 |
| 2024             |        9 |              3 |                33.3% | 12.1% to 64.6% |            6 |          0 |                    -1.18 |
| 2025             |       20 |             13 |                65.0% | 43.3% to 81.9% |            7 |          0 |                    +1.10 |
| 2026             |        3 |              1 |                33.3% |  6.1% to 79.2% |            2 |          0 |                    -0.59 |
| since 2024-01-01 |       32 |             17 |                53.1% | 36.4% to 69.1% |           15 |          0 |                    +0.01 |

What this table says: the share was above 53% in 5 of 12 years, and 53.1% on 32 trades since 2024.

## Reported only: BANKNIFTY's put on real prices, 2020-01 to 2024-10

Each graded BANKNIFTY trade from 2020-01-01 to 2024-10-31 was priced as a bought at-the-money put on real traded
prices. One lot is 15 units (row 64's lot). Every rupee figure is after the discount broker's charges (costs.py) and the
measured half-spread of Rs 0.225 a unit at entry and again at exit (row 64). The half-spread is half the gap between
the best buy and sell quotes, paid on every order.

72 trades fell in this window; 72 could be priced. None was left out.

Each row is one position size on the test capital, over the 72 priced trades in 2020-01 to 2024-10 (58 months).

- size: one lot; risk-managed (the most lots whose worst losing run stays at or under 20% of the test capital); all-in (as many lots as the test capital buys at the average premium)
- lots: lots of 15 units
- Rs a trade after cost: average rupees per trade after all costs
- Rs a month after cost: total rupees after cost divided by the 58 calendar months
- worst losing run, Rs: the largest fall from a high point to a later low point of the running total (the drawdown), in rupees
- worst run, % of the test capital: that worst losing run as a share of the test capital

| size         |   lots |   Rs a trade after cost |   Rs a month after cost |   worst losing run, Rs |   worst run, % of the test capital |
|:-------------|-------:|------------------------:|------------------------:|-----------------------:|-----------------------------:|
| one lot      |      1 |                      -9 |                     -11 |                  2,927 |                         0.3% |
| risk-managed |     68 |                    -596 |                    -740 |                199,004 |                        19.9% |
| all-in       |    203 |                  -1,780 |                  -2,210 |                594,084 |                        59.4% |

What this table says: the put lost money after cost on these 72 trades, Rs 11 a month on one lot and Rs 740 a month at
the risk-managed size; the average is -0.21 luck-wobbles from zero, so it is indistinguishable from nothing.

Why. On these priced trades the target came first on 54.2%. A target-first trade made Rs 261 a lot on average; a
stopped one lost Rs 336; the one timeout lost Rs 54. The loss is bigger than the win because of time decay and costs.
At those averages the put breaks even only when the target comes first on 55.6% of trades (BANKNIFTY's own break-even
share; NIFTY's was 52.9%).

Each row is one calendar year of the priced BANKNIFTY puts; the last row is 2024-01 to 2024-10.

- year: calendar year (2024 ends on 2024-10-31)
- priced trades: trades with a real put price at entry and at exit
- target-first share: share of those trades whose index target came first, in %
- Rs a trade after cost, one lot: average rupees per trade for one lot of 15, after all costs
- Rs in total after cost, one lot: the year's total rupees for one lot of 15, after all costs

| year             |   priced trades |   target-first share |   Rs a trade after cost, one lot |   Rs in total after cost, one lot |
|:-----------------|----------------:|---------------------:|---------------------------------:|----------------------------------:|
| 2020             |              16 |                50.0% |                              -34 |                              -550 |
| 2021             |              15 |                66.7% |                             +101 |                            +1,509 |
| 2022             |              24 |                45.8% |                              -80 |                            -1,924 |
| 2023             |               9 |                77.8% |                             +138 |                            +1,241 |
| 2024             |               8 |                37.5% |                             -113 |                              -907 |
| since 2024-01-01 |               8 |                37.5% |                             -113 |                              -907 |

What this table says: after cost, the put made money in 2 of 5 years on one lot, and lost in 2024 (to October), the
most recent priced stretch.

## Reported only: NIFTY's recent minutes, as a running tally

The file data/NIFTY 50_1min_forward.csv holds NIFTY minutes from 2026-09-22 to 2026-10-14 (15 days). Its first day has
no previous session in the file, so its gap cannot be measured; it is left out (AMENDED AT REVIEW: a forced choice the
row did not cover). These are index outcomes only: the file has no option prices.

Weekdays with no minutes in the file: 2026-10-02, 2026-10-05. 2026-10-02 is a market holiday (Gandhi Jayanti). If any
other of these was a trading day, the next day's gap was measured against the wrong previous close; this run did not
check the holiday list.

Each row is one recent NIFTY day that had the state, so one short trade.

- date: the trading day
- entry: the entry minute (India time, start of the minute)
- gap up: the day's first open against the previous session's last minute, in %
- result: target first, stop first (a minute touching both counts as the stop) or timeout
- exit: the minute the trade ended
- short's index change at exit: the index move from entry to exit for a short, in % (positive = the index fell)

| date       |   entry |   gap up |     result |   exit |   short's index change at exit |
|:-----------|--------:|---------:|-----------:|-------:|-------------------------------:|
| 2026-10-09 |   09:26 |   +0.38% | stop first |  09:27 |                         -0.08% |

What this table says: 0 of 1 recent trades hit the target first: far too few trades to say anything, so this is only a
running tally.

## How the trade is defined (row 71's code, unchanged)

- Gap up: the day's first bar opens above the previous session's last-minute close in the same file.
- Entry: the first minute from 09:20 to 09:29 whose close is at or above the day's first open, and whose high so far
  came before its low so far. A minute where one bar holds both is not in the state. One trade a day at most.
- 1:1 short at 0.10%: target 0.10% below the entry close, stop 0.10% above. The first later minute touching a level
  decides; a minute touching both is the stop; 50 minutes or 15:15, whichever first, else a timeout.
- Target-first share: trades whose target came first / all trades. Timeouts count as not target first.
- Luck-wobble: how far the share would move by chance alone, worked out from whole days (GLOSSARY.md: t-stat).
- Code: 72_gapup_put.py imports 71_colab_probability.py and uses its build_events, build_outcomes and
  prob_table selection. Every trade is in results/72_trades.csv.

## The three things to take away

1. The 09:20 gap-up short did not hold up on BANKNIFTY, the fresh data: 53.9% of 191 trades hit the target first, only 0.26 luck-wobbles above the 53% a bought put needs, where more than 2 were needed.
2. On real BANKNIFTY put prices (2020-01 to 2024-10, reported only) it lost Rs 11 a month a lot after cost. The put needed the target first on 55.6% of trades to break even and got 54.2%.
3. The rule tested is exactly row 71's (its 114 and 126 NIFTY trades were reproduced). So row 71's NIFTY line is best read as one of the about 5 in 88 that look good by luck. Nothing here is ready to trade.
