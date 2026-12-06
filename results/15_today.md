# Where we are right now - NIFTY state as of 2026-09-11

## 0. Which data this is, and how fresh it is

Source for everything below: the Yahoo daily snapshot `data/NIFTY 50_yahoo_daily.csv`, 2,880 trading days from 2015-01-02 to 2026-09-11. Last complete day in the saved snapshot: **2026-09-11**. This report was produced at 2026-09-11 20:00 IST.

**Odds are counted only from days on or before 2026-05-15** (2,797 days, 2,795 usable day-pairs). That is the freeze date: the last day steps 1-10 saw, and the same training set as the forward test in step 11. The **83 trading days after it are read for the current state only and never enter the counts**, so every forecast below is out-of-sample and the forward-test data is untouched.

Because the counts are Yahoo-based and frozen at that date, they differ slightly from the Kaggle-based tables in steps 9, 10 and 14. Compare rows within this report, not across reports.

No incomplete trailing day was reported by the feed on this run (run with --refresh to check the live feed).

So the most recent day that can be labelled is **2026-09-11**. That is the 'today' of this report. Everything about the following day is a forecast.

Sanity check on the source: 0 of 2,880 rows have open = close = previous close (a stale or non-trading row Yahoo sometimes emits). None, so no stale rows are polluting the FLAT counts.

## 1. What actually happened on the last 5 trading days

One row is one trading day. What the columns mean:

- **prev close / open / close** - yesterday's closing price, this morning's opening price, this evening's closing price.
- **gap %** - open against the previous close. How far it jumped overnight, while you slept.
- **session %** - close against that same morning's open. What it did during the day.
- **day %** - close against the previous close. The two legs put together.
- **GAP** - UP above +0.15%, DN at or below -0.15%, otherwise FLAT.
- **SESSION** - UP above +0.25%, DN at or below -0.25%, otherwise FLAT.
- **X** - the day's label, written GAP/SESSION.

| date | prev close | open | close | gap % | session % | day % | GAP | SESSION | X |
|---|---|---|---|---|---|---|---|---|---|
| 2026-09-07 | 23,897.70 | 23,883.15 | 23,779.15 | -0.061 | -0.435 | -0.496 | FLAT | DN | FLAT/DN |
| 2026-09-08 | 23,779.15 | 23,743.10 | 23,635.10 | -0.152 | -0.455 | -0.606 | DN | DN | DN/DN |
| 2026-09-09 | 23,635.10 | 23,522.05 | 23,431.50 | -0.478 | -0.385 | -0.861 | DN | DN | DN/DN |
| 2026-09-10 | 23,431.50 | 23,446.60 | 23,477.80 | +0.064 | +0.133 | +0.198 | FLAT | FLAT | FLAT/FLAT |
| 2026-09-11 | 23,477.80 | 23,270.30 | 23,398.10 | -0.884 | +0.549 | -0.339 | DN | UP | DN/UP |

Worth seeing before you trust the label: 2026-09-08 gapped -0.1516%, which is 0.0016 points past the 0.15% line. It is labelled **DN**, but it is a coin's thickness from **FLAT**. Every case below that uses that day inherits that knife edge.

## 2. The current state

- **X(t) = DN/UP** - the most recent complete day, 2026-09-11: gapped -0.884% (DN) and then the session ran +0.549% (UP).

- **X(t-1) = FLAT/FLAT** - the day before, 2026-09-10: gapped +0.064% (FLAT) and then the session ran +0.133% (FLAT).

So the two-day history the market is currently showing is: **FLAT/FLAT, then DN/UP** (oldest first). That is the case looked up below.

## 3. Forecast for the NEXT DAY'S GAP

This is the question you can ask at the close. The gap has not happened yet, so this is the only thing being predicted here - not the session, not the direction of the day.

One row is one way of asking. Each cell reads 'share (times it happened / times the condition occurred)'; 'n days' is that denominator.

- **base rate** - ignores today entirely, counts every day in history. This is the number a conditional forecast has to beat to be worth anything.
- **X(t) = ...** - counts only the days that looked like today.
- **X(t-1), X(t) = ...** - counts only the days where the two days before also matched.

| conditioned on                  | gap UP            | gap FLAT         | gap DN           |   n days |
|:--------------------------------|:------------------|:-----------------|:-----------------|---------:|
| base rate: any day at all       | 49.6% (1387/2795) | 29.2% (815/2795) | 21.2% (593/2795) |     2795 |
| X(t) = DN/UP                    | 53.1% (111/209)   | 28.2% (59/209)   | 18.7% (39/209)   |      209 |
| X(t-1), X(t) = FLAT/FLAT, DN/UP | 41.2% (7/17)      | 41.2% (7/17)     | 17.6% (3/17)     |       17 |

How much history each line above rests on:
- base rate: any day at all: rests on 2795 days.
- X(t) = DN/UP: rests on 209 days.
- X(t-1), X(t) = FLAT/FLAT, DN/UP: rests on **17 days. Under 50 - this is not a probability, it is an anecdote. Do not lean on it.**


Which of the two to believe. The one-day condition rests on 209 days, the two-day condition on only 17. Narrowing the condition looks like it sharpens the answer, but it does so by throwing history away, and the fewer days a row has the more it wanders on its own.

- one-day row: moves the biggest band by **3.5 points** away from the base rate; its own random wobble at 209 days is about ±6 points. The move is inside the wobble, so treat it as nothing.

- two-day row: moves the biggest band by **12.0 points**; its wobble at 17 days is about ±22 points. The move is inside the wobble, so treat it as nothing.

**More trustworthy: the one-day row, X(t) = DN/UP**, purely because 209 days is 12x the evidence of 17. Read the two-day row as colour, not as a number.

## 4. Then the SESSION, once you can see which gap actually appeared

Tomorrow at 09:15 the gap is on your screen and stops being a forecast. Only then do you read the block below that matches it. Nothing here is usable before the gap is visible.

All three blocks have the same shape. A row is how narrowly the history is filtered; a column is what the session then did.

- rows, widening to narrowing: **base rate** (all days) -> **gap only** (every day that opened with that kind of gap) -> **today + gap** -> **yesterday + today + gap**.
- **session UP / FLAT / DN** - where the close landed against that same morning's open.
- **not UP** = FLAT or DN together, i.e. it did not run away from you on the upside.
- **not DN** = UP or FLAT together, i.e. it did not fall away on the downside.
- every cell reads 'share (count / denominator)'.

### 4a. If tomorrow's gap turns out to be UP

Rows: how narrowly the history is filtered, widest first. Columns: what the session did. Each cell is 'share (count / denominator)'.

| conditioned on                               | session UP       | session FLAT     | session DN        | not UP            | not DN            |   n days |
|:---------------------------------------------|:-----------------|:-----------------|:------------------|:------------------|:------------------|---------:|
| base rate: any day, any gap                  | 32.3% (904/2795) | 30.1% (842/2795) | 37.5% (1049/2795) | 67.7% (1891/2795) | 62.5% (1746/2795) |     2795 |
| gap UP only                                  | 32.1% (445/1387) | 30.2% (419/1387) | 37.7% (523/1387)  | 67.9% (942/1387)  | 62.3% (864/1387)  |     1387 |
| today X(t) = DN/UP, then gap UP              | 37.8% (42/111)   | 12.6% (14/111)   | 49.5% (55/111)    | 62.2% (69/111)    | 50.5% (56/111)    |      111 |
| X(t-1), X(t) = FLAT/FLAT, DN/UP, then gap UP | 14.3% (1/7)      | 14.3% (1/7)      | 71.4% (5/7)       | 85.7% (6/7)       | 28.6% (2/7)       |        7 |

How much history each line above rests on:
- base rate: any day, any gap: rests on 2795 days.
- gap UP only: rests on 1387 days.
- today X(t) = DN/UP, then gap UP: rests on 111 days.
- X(t-1), X(t) = FLAT/FLAT, DN/UP, then gap UP: rests on **7 days. Under 50 - this is not a probability, it is an anecdote. Do not lean on it.**

Read against the base rate in the first row: session UP 32.3% (904/2795), FLAT 30.1% (842/2795), DN 37.5% (1049/2795), not UP 67.7% (1891/2795), not DN 62.5% (1746/2795). If a conditional row is close to those, the condition told you nothing.

### 4b. If tomorrow's gap turns out to be FLAT

Rows: how narrowly the history is filtered, widest first. Columns: what the session did. Each cell is 'share (count / denominator)'.

| conditioned on                                 | session UP       | session FLAT     | session DN        | not UP            | not DN            |   n days |
|:-----------------------------------------------|:-----------------|:-----------------|:------------------|:------------------|:------------------|---------:|
| base rate: any day, any gap                    | 32.3% (904/2795) | 30.1% (842/2795) | 37.5% (1049/2795) | 67.7% (1891/2795) | 62.5% (1746/2795) |     2795 |
| gap FLAT only                                  | 30.7% (250/815)  | 32.6% (266/815)  | 36.7% (299/815)   | 69.3% (565/815)   | 63.3% (516/815)   |      815 |
| today X(t) = DN/UP, then gap FLAT              | 33.9% (20/59)    | 25.4% (15/59)    | 40.7% (24/59)     | 66.1% (39/59)     | 59.3% (35/59)     |       59 |
| X(t-1), X(t) = FLAT/FLAT, DN/UP, then gap FLAT | 57.1% (4/7)      | 42.9% (3/7)      | 0.0% (0/7)        | 42.9% (3/7)       | 100.0% (7/7)      |        7 |

How much history each line above rests on:
- base rate: any day, any gap: rests on 2795 days.
- gap FLAT only: rests on 815 days.
- today X(t) = DN/UP, then gap FLAT: rests on 59 days.
- X(t-1), X(t) = FLAT/FLAT, DN/UP, then gap FLAT: rests on **7 days. Under 50 - this is not a probability, it is an anecdote. Do not lean on it.**

Read against the base rate in the first row: session UP 32.3% (904/2795), FLAT 30.1% (842/2795), DN 37.5% (1049/2795), not UP 67.7% (1891/2795), not DN 62.5% (1746/2795). If a conditional row is close to those, the condition told you nothing.

### 4c. If tomorrow's gap turns out to be DN

Rows: how narrowly the history is filtered, widest first. Columns: what the session did. Each cell is 'share (count / denominator)'.

| conditioned on                               | session UP       | session FLAT     | session DN        | not UP            | not DN            |   n days |
|:---------------------------------------------|:-----------------|:-----------------|:------------------|:------------------|:------------------|---------:|
| base rate: any day, any gap                  | 32.3% (904/2795) | 30.1% (842/2795) | 37.5% (1049/2795) | 67.7% (1891/2795) | 62.5% (1746/2795) |     2795 |
| gap DN only                                  | 35.2% (209/593)  | 26.5% (157/593)  | 38.3% (227/593)   | 64.8% (384/593)   | 61.7% (366/593)   |      593 |
| today X(t) = DN/UP, then gap DN              | 38.5% (15/39)    | 15.4% (6/39)     | 46.2% (18/39)     | 61.5% (24/39)     | 53.8% (21/39)     |       39 |
| X(t-1), X(t) = FLAT/FLAT, DN/UP, then gap DN | 66.7% (2/3)      | 0.0% (0/3)       | 33.3% (1/3)       | 33.3% (1/3)       | 66.7% (2/3)       |        3 |

How much history each line above rests on:
- base rate: any day, any gap: rests on 2795 days.
- gap DN only: rests on 593 days.
- today X(t) = DN/UP, then gap DN: rests on **39 days. Under 50 - this is not a probability, it is an anecdote. Do not lean on it.**
- X(t-1), X(t) = FLAT/FLAT, DN/UP, then gap DN: rests on **3 days. Under 50 - this is not a probability, it is an anecdote. Do not lean on it.**

Read against the base rate in the first row: session UP 32.3% (904/2795), FLAT 30.1% (842/2795), DN 37.5% (1049/2795), not UP 67.7% (1891/2795), not DN 62.5% (1746/2795). If a conditional row is close to those, the condition told you nothing.

## 5. Closing honesty note - what these numbers are not

Every number above is a historical frequency: out of the n days that looked like this, this many did that. It is not a prediction, and nothing above is fitted, weighted or optimised.

Step 12 of this project ran the identical search over data with no memory in it at all - shuffled returns, then block-shuffled returns - to see what the search finds when there is provably nothing to find. On pure noise it routinely produced a best edge of about **13 points**, and the 95th percentile of its best edge was 17.4 points (i.i.d.) or 24.3 points (20-day blocks). The best edge this project has found on real NIFTY data is **13.1 points**, which sits right on top of what noise produces. So: the base rate is printed next to every conditional number above precisely so you can see for yourself whether the condition moved anything. In most rows it will not have.

Two further limits worth keeping in view. First, the FLAT half-widths (0.15% for the gap, 0.25% for the session) are a choice, not a fact of the market - move them and some days change label. Second, the whole report reads off the Yahoo series, both for today's state and for the historical counts. That is deliberate: Yahoo and the Kaggle minute data disagree on the gap band for about 11.5% of days, so mixing them would look up today's Yahoo state in a Kaggle-labelled history and quietly answer a different question. The price of the consistency is that these counts differ slightly from the Kaggle-based tables in steps 9 and 10. Third, the counts stop at the freeze date, so a case that has occurred since then adds nothing to its row here. That is on purpose: the days after the freeze are the forward test, and evidence cannot be both the exam and the textbook.
