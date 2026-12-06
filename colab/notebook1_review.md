Terms are explained in plain words in GLOSSARY.md (project root).

# Review of the hand-written Colab notebook "Another copy of research nifty 50 data"

What was reviewed: `colab/notebook1_research_nifty50.txt`, 29 cells, extracted 2026-09-17. Line numbers below are line numbers
in that file. Three cells are trimmed in it because they embed data or printed output; the untrimmed copy
`colab/notebook1_research_nifty50_raw.txt` was used to confirm those are data, not logic.

Nothing in the notebook was edited or run. One scratch script was run against `data/NIFTY 50_minute.csv` to check bar sizes
and the cost in points; those numbers appear in section 5.

The question being answered: "enter at the middle of the first hour's range, short (buy a put), target a 1% option move
(about 5 NIFTY points), stop 10 points; test target-to-stop 1:2 up to 1:10; how many trades would I have to win and how many
am I actually winning? Which snippet is correct?"

## The short answer, before the detail

No cell in the notebook implements that test. Nothing marks the 09:15-10:15 high and low. Nothing computes a midpoint.
The string "10:15" appears only as an example time inside three docstrings (lines 4796, 5154, 5456).

The cells that come closest are **cell 25** (builds the per-minute feature table) and **cell 29** (checks target-before-stop).
Together they are the right machinery pointed at the wrong entry: entry is every minute that matches a price filter, the units
are percent rather than points, there is no cost anywhere, and the time stop is 10-50 minutes rather than 15:15.

The feeling that "the target is always achieved" comes from cells 9-15. Those cells measure how often price touches a small
target within T minutes, **with no stop at all**. Any tiny target is reached often when nothing can knock you out first.

## 1. Cell map

One row is one cell of the notebook, numbered as Colab's editor handed them over (which is not the order he wrote them in).

- **cell**: the cell number in the extracted file.
- **what it does**: one plain sentence.
- **needs**: files, or variables that an earlier cell must have defined, before this cell can run.
- **standalone**: can it run on its own after a fresh restart, given the files it names. "no" means it needs an earlier cell.
- **data/output**: is the cell prose, notes, or embedded data rather than logic.
- **verdict**: keep, duplicate of cell N, broken, or superseded.

| cell | what it does | needs | standalone | data/output | verdict |
|---|---|---|---|---|---|
| 1 | Mounts Drive, sets `INPUT_FILE` / `TIME_FRAME` / `OUTPUT_DIR` / `OUTPUT_FILE`, unzips the Kaggle file | zip on Drive | yes | no | keep (config for cells 6-15) |
| 2 | Cells 1, 3, 4, 5, 6, 7 pasted end to end with `# %%` markers; Colab's whole-notebook model, not a cell he wrote | same as 1+6+7 | yes | trimmed; embeds 471,578 chars of output | duplicate of 1+3+4+5+6+7 (extraction artefact) |
| 3 | Commented-out copy of kaggle.json | none | yes | no | keep (inert) |
| 4 | Commented-out Kaggle download | none | yes | no | keep (inert) |
| 5 | Commented-out copy of cell 1's unzip block | none | yes | no | duplicate of cell 1 |
| 6 | `NiftyDataProcessor` class: load, filter 09:15-15:30, resample, returns, outlier flag, export | `TIME_FRAME` (cell 1) | no | no | keep, but broken output path (see 3.7) |
| 7 | Reads cell 6's CSV, normality tests, sigma bounds, four plots, exports summaries | `OUTPUT_FILE`, `OUTPUT_DIR` | no | no | keep (descriptive only; not a trade test) |
| 8 | One line of prose: "below code can be converted to separate project" | none | yes | prose | keep (a note) |
| 9 | His "#1": after a drop, how often does price come back to entry within 15-120 min | `INPUT_FILE`, `RESAMPLE_FREQ`, `OUTPUT_DIR` | no | no | superseded by cell 10 |
| 10 | His "2": cell 9 with the market-hours filter and the resample switched on | same as 9 | no | no | superseded by cell 13; no stop anywhere |
| 11 | His "#3": same idea, adds a `TARGETS` list and an end-of-day window | `INPUT_FILE`, `OUTPUT_DIR` | no | no | superseded by cell 13 |
| 12 | His "4": splits targets into rebound and continuation lists, adds a cutoff-as-entry option | `INPUT_FILE`, `OUTPUT_DIR` | no | no | superseded by cell 13 |
| 13 | His "#11": one signed `CHANGE_PERCENTAGES` list, 40 targets, per-minute histograms | `INPUT_FILE`, `TIME_FRAME` | no | no | best of 9-15, but still no stop |
| 14 | Reads cell 13's `stats_summary.csv` and prints the top 10 rows by hit probability | cell 13's CSV | no | no | keep (a printer) |
| 15 | His "12": cell 13 rewritten to use the previous day's close as the reference price | `INPUT_FILE` | no | no | superseded by cell 21 (which also uses prev close) |
| 16 | His prose note: the crossing candle may already contain the target; we must also measure the opposite move | none | yes | prose | keep (this is the specification of the stop) |
| 17 | His prose note: the full requirements list, including "assume the stop was hit first" | none | yes | prose | keep (the spec everything after it tries to meet) |
| 18 | His prose note about matching open/high/low/cmp, plus a pasted diagram | none | yes | prose + 217,596 chars of base64 image | keep (a note) |
| 19 | "Version 2.0" pattern matcher: entry at the crossing price, same-candle worst case | `INPUT_FILE` | no | no | superseded by cell 21 |
| 20 | His prose note giving the input format and the `require_order` idea | none | yes | prose | keep (a note) |
| 21 | Full historical scan: every minute is an entry, 16 fixed target/stop pairs, writes `detailed_events.csv` | `INPUT_FILE`, VIX file, `TIME_WINDOWS`, `EPS_PCT` | no | no | real logic, but all 16 pairs are 1:1; summary groups on a float (see 3.6) |
| 22 | The `query_pattern` v2.1 signature and docstring only; the function body is missing | nothing runs | yes | no | broken fragment; duplicate of the opening of cell 24 |
| 23 | Builds `events_df` with the **whole day's** high and low attached to every minute | NIFTY + VIX files | yes | no | **broken: look-ahead** (see 3.1); superseded by cell 25 |
| 24 | v2.1 `query_pattern`: filters a table that already carries a `result` column | an events table with `result` | no | no | superseded by cell 29; silently returns 0% on the wrong table (see 3.5) |
| 25 | Builds `events_df` with the high and low **up to each minute**, saves `events_df.csv` | NIFTY + VIX files | yes | no | **keep** — this is the corrected feature table |
| 26 | `query_pattern` that computes target-before-stop itself | `events_df.csv` | no | no | **broken: crashes on return** (see 3.4) |
| 27 | Same query, filters rewritten as one boolean mask | `events_df.csv`, `indexed_df` | no | no | duplicate of cell 28's logic, faster filters |
| 28 | Same query with a (date, minute) index for fast forward lookup, plus a `__main__` demo | `events_df.csv`, `indexed_df` | no | no | superseded by cell 29 |
| 29 | "probabily main code": filters, picks one trade per cooldown window, counts target / stop / ended-in-profit, runs live | `events_df.csv` (cell 25) | no | no | **keep** — this is the newest and cleanest test |

What this table says: of 29 cells, 8 are prose or inert, 2 are extraction artefacts or fragments, 12 are earlier drafts that a
later cell replaces, and only 2 are worth keeping — cell 25 and cell 29.

### The order he meant, reconstructed

He numbered his own drafts inside their docstrings, which settles most of the order: cell 9 is "#1", cell 10 is "2",
cell 11 is "#3", cell 12 is "4", cell 13 is "#11", cell 15 is "12", cell 19 is "Version 2.0", cell 22/24 are "v2.1".

The chain that actually runs today is short: **cell 1** (paths) → **cell 25** (build `events_df.csv`) → **cell 29** (query it).
Cells 6 and 7 are a separate, unrelated branch that ends in a normality report and feeds nothing else.

Where I am unsure, and why:

- Whether cell 21 ever finished. It writes `detailed_events.csv`, which is the table cell 24 expects, but the live call at the
  bottom of cell 29 loads `events_df.csv` from cell 25 instead. So either 21 was abandoned, or its output was never wired up.
- Whether cells 9 and 10 ever ran at all. `RESAMPLE_FREQ` is commented out at lines 1455 and 1942 and defined nowhere else, so
  the `print` at line 1465 raises `NameError` on a clean kernel.
- Cell 2's position. It is Colab's synthetic "unattached model", not a cell he typed, so it has no place in the order.

## 2. Which snippet is "the correct one"

None of them implement the test he described. But three cells do implement *a* target-before-stop test, and they differ.
The comparison below is what matters, because the differences change the answer.

One row is one of the three candidate cells that compute target-before-stop.

- **cell**: cell number.
- **entry**: where the trade is opened.
- **direction**: long, short, or both.
- **exits from**: the first bar allowed to close the trade.
- **same-bar rule**: what happens when one bar touches both the target and the stop.
- **denominator**: what the probability is divided by.
- **runs?**: does the cell complete without an error.

| cell | entry | direction | exits from | same-bar rule | denominator | runs? |
|---|---|---|---|---|---|---|
| 21 | every minute's close, all day | both, via 16 fixed pairs, all 1:1 | bar i+1 | counted as a stop (line 4541) | a groupby on a float (see 3.6) | yes, but the summary is useless |
| 26 | every matching minute's close | set by the sign of the target | bar i+1 | counted as a stop (line 6086) | mutated inside the loop (see 3.3) | **no** — `NameError` at line 6152 |
| 29 | first matching minute, then one per cooldown | set by the sign of the target | bar i+1 | counted as a stop (line 6994) | count of selected trades | yes |

What this table says: cell 29 is the only one of the three that both runs and counts its denominator correctly, so it is the
one to keep.

Worth noticing: all three check exits from the bar **after** entry, never on the entry bar itself. That is the one thing the
notebook gets right everywhere, and it is the mistake this kind of code usually makes.

### Every logic difference between cells 21, 26 and 29

1. **Trade selection.** Cell 21 and cell 26 treat every matching minute as a separate trade. Consecutive minutes on the same
   day overlap almost completely, so they are the same trade counted many times, and `n` is far larger than the number of
   independent bets. Cell 29 adds `min_gap_between_trades_min` (line 6900, default 15) and keeps one trade per gap — the
   single biggest improvement in the notebook. It does not remove the overlap, though: the gap is measured between *entries*,
   so with `min_gap_between_trades_min=11` and `hit_target_within_min=50` in the live call, up to four trades are open at
   once and still share the same bars.
2. **The denominator.** Cell 26 sets `N_total = len(df)` *inside* the per-trade loop (line 6059) and then subtracts 1 from it
   (line 6086), so the final value depends only on what the last trade did. Cell 29 fixes `N_total = len(trades_df)` once,
   before the loop.
3. **What counts as "ended well".** Cell 29 counts `close_profit` twice over: once when the target is hit (line 7000) and
   again when neither is hit but the last close is favourable (line 7012). That is a deliberate "did not lose" measure, not a
   bug, but the printed label "Probability of being profitable" hides that it ignores how much a loser lost.
4. **Ratios tested.** Cell 21's 16 pairs (line 4499) are all 1:1: `(0.05, -0.05) ... (1.0, -1.0)`. Cell 29's live call at
   lines 7155-7157 sets `same_pct = 0.3`, `target_pct = i*0.3`, `stop_loss_pct = i*-(0.3*0.5)` — a target **twice** the stop.
   That is the mirror image of the trade he is asking about, where the stop is twice the target.
5. **Time stop.** Cell 21 sweeps `TIME_WINDOWS`. Cell 26 defaults to 10 minutes (line 5795). Cell 29 defaults to 10 and the
   live call uses 50 (line 7176). None of them uses 15:15.
6. **Cost.** None of the three subtracts anything. Not once in 7,192 lines.

**Keep cell 29**, fed by cell 25. Reasons, in order: it is the only one that runs; it is the only one that stops counting the
same trade a dozen times; and its denominator is fixed before the loop instead of during it.

## 3. Bugs and look-ahead, line by line

These are the problems in the cells worth keeping (25 and 29) plus the two cells they replace, so he can see why they were
replaced. Each item quotes the exact line and gives a one-line fix. The notebook is not rewritten here.

**3.1 Look-ahead, the worst one — cell 23, lines 4981 and 4993.**

```python
    max_high = group['high_so_far'].max()
    ...
    group['time_of_high'] = time_of_high
```

`group` is a whole trading day, so `max_high` is the **day's** high, and it is written onto every minute of that day,
including 09:16. Every row in cell 23's `events_df` therefore knows the day's high, the day's low, and which came first,
hours before they happened. `high_low_order` is the same story. Any probability computed from that table is meaningless.
Fix: this is exactly what cell 25 already does correctly — delete cell 23 and use cell 25.

**3.2 Cell 25 is the fix, and it is correct — line 5647.**

```python
        high_first_idx = rows_so_far[rows_so_far['high'] >= current_high_so_far].index[0]
```

`rows_so_far = group.loc[:idx]` stops at the current minute, so the high, the low and their order use only past bars.
This is right. No fix needed.

One thing that looks like a bug here and is not: `group['high'].cummax()` includes the current bar's own high in
`high_so_far` at that minute. That is fine, because entry is at the same bar's **close**, by which time that bar's high has
already happened and is known. A range built this way does not peek.

**3.3 Cell 26, the denominator moves — lines 6059 and 6086.**

```python
        N_total = len(df)
            ...
                N_total -= 1
```

`N_total = len(df)` sits inside `for idx, row in df.iterrows()`, so it is reset on every trade. The `-= 1` on the same-bar
case only survives if it happens on the very last trade. Fix: move `N_total = len(df)` above the loop (cell 29 does this).

**3.4 Cell 26 cannot return — line 6152.**

```python
        'targetProbability_pct': float(targetProbability * 100) if not np.isnan(targetProbability_pct) else np.nan,
```

`targetProbability_pct` is the key being defined; it does not exist yet when the condition reads it. Every call raises
`NameError`. Fix: test `targetProbability`, not `targetProbability_pct`.

**3.5 Cell 24 silently answers zero — line 5398.**

```python
            N_success = 0
```

That is the `else` branch of `if 'result' in tw_results.columns:`. The tables built by cells 23 and 25 have no `result`
column, so cell 24 reports 0 successes and a 0.0% probability instead of raising. Fix: raise instead of defaulting, or only
ever feed cell 24 the table from cell 21.

**3.6 Cell 21's summary groups on a float — line 4584.**

```python
group_cols = ['trigger_pct', 'target_pct', 'stoploss_pct', 'time_window_min']
```

`trigger_pct` is a continuous percentage, different on essentially every minute. Grouping on it gives one group per event, so
`P_total_instances` is 1 and every probability printed is 0% or 100%. Fix: bin it, e.g. `df['trigger_pct'].round(1)`.

**3.7 Cell 6 writes where cell 1 is not reading — cell 1 sets `/content/drive0/...`, cell 6's `__main__` resets
`OUTPUT_DIR = '/content/drive/MyDrive/<data folder>/...'` (no "0").** The two paths differ by one character, so cell 7 can read a
stale file from an earlier run without any warning. Fix: delete the `OUTPUT_DIR` reassignment in cell 6 and use cell 1's.

**3.8 Cells 9 and 10 look forward across the overnight gap — lines 1602 and 2089.**

```python
        future_df = df.loc[drop_time:].iloc[1:121]  # Next 120 minutes
```

`.iloc[1:121]` takes the next 120 **rows**, not the next 120 minutes. In cell 9 the market-hours filter is commented out
(line 1500), so those rows run past 15:29 into the next session, and a "reversal within 120 minutes" can be a gap that
happened overnight. Fix: slice by timestamp within the same date, as cell 29 does at line 6984.

**3.9 Cells 9 and 10 look for the wrong sign — lines 1573 and 2060.**

```python
    drop_threshold = -drop_pct
```

`DROP_PERCENTAGES = [-0.23]`, so `drop_threshold` is `+0.23`. The condition that follows then finds minutes where the
cumulative move crosses **downward through +0.23%**, not minutes with a 0.23% drop. Fix: `drop_threshold = drop_pct`.

**3.10 Off-by-one in the stop and target check: there is none, and that is correct.** Cell 29, line 6984, searches
`events_df.minute_index > r.minute_index`, strictly greater. Cell 21 slices `future_highs = highs[i+1:]`. Cell 26 uses
`minute_index > current_minute`. So no cell can exit on the bar it entered on. Leave this alone.

**3.11 How a bar that touches both is handled — cell 29, lines 6994-6997.**

```python
            if hit_target and hit_stop:
                stop += 1
```

The stop is assumed to have come first. This is the conservative choice and it matches what he asked for himself in cell 17,
point 7. It is also the choice that matters most here: at a 5-point target and a 10-point stop the pair spans 15 points, and
**5.1% of one-minute NIFTY bars have a range of 15 points or more**, so this rule fires on about one bar in twenty. Keep it.

**3.12 Cost is not handled at all.** No cell subtracts brokerage, STT, exchange charges or spread. Searching the whole file
for a cost variable returns nothing. This is the difference between a result and a decision (see section 5).

**3.13 What "win" means in his code — cell 29, lines 6999-7000 and 7012.** A win is "a later bar's high or low touched the
target price, before any bar touched the stop price, within `hit_target_within_min` minutes".

Three things follow. Touching is not filling, so nothing is assumed about slippage. A trade where neither level is touched is
not a loss, only a non-win, and is separately counted as "profitable" when the last close is on the right side. And nothing
is measured in money — the output is counts, not rupees.

**3.14 Cell 6 turns every overnight gap into an intraday return — line 227.**

```python
        self.df_resampled['return_pct'] = self.df_resampled['close'].pct_change() * 100
```

The OHLC resample above it is correctly grouped by date, but this line is not. `pct_change()` runs down the whole stitched
series, so the first bar of each day is compared with the last bar of the *previous* day. Every trading day contributes one
"intraday return" that is really an overnight gap. Cell 7's normality tests, sigma bounds and 68-95-99.7 table are all built
on that column. Fix: `groupby(df.index.date)['close'].pct_change()`.

**3.15 Cell 10 resamples across the overnight boundary — line 2002.**

```python
    df = df.resample(RESAMPLE_FREQ).agg(ohlc_dict).dropna()
```

No `groupby(date)`, unlike cell 6 which does group. At `RESAMPLE_FREQ = '15min'` the bucket that starts at 15:15 swallows the
next session's 09:15 bar, so one bar per day closes using the following morning's prices. Fix: group by date first, as cell 6
already does for its OHLC aggregation.

**3.16 Days are not filtered for completeness.** `mclib.py` keeps only days with at least 300 one-minute bars (2,794 of 2,799
days in the file). Cells 23, 25 and 29 apply no such filter and no `between_time('09:15','15:30')`, so short sessions,
outage days and any stray out-of-hours bars are treated as normal days. Fix: add both filters in cell 25, so everything
downstream inherits them.

## 4. What his code measures, against what roadmap row 39 measures

One row is one design choice that the two tests make differently. When file 39 lands, these are the differences that have to
be reconciled before the two sets of numbers can be compared.

- **choice**: the part of the trade definition.
- **his cell 29 (as written)**: what the notebook does today.
- **roadmap row 39**: what the pre-registered test does.
- **why it matters**: the effect on the answer.

| choice | his cell 29 (as written) | roadmap row 39 | why it matters |
|---|---|---|---|
| entry trigger | any minute whose current %, running high % and running low % fall inside tolerance bands | the first cross of the 09:15-10:15 midpoint after 10:15 | his entry is a price-similarity search over the whole day; row 39's is one specific level at one specific time |
| VIX filter | present in the code but switched off: `vix_tol_frac=3` at line 7175 gives a band of -60 to +120 | none | they agree, but by accident; if he ever narrows that band the two stop being comparable |
| how many trades a day | one per 15-minute cooldown, many per day | one trade a day | overlapping trades inflate `n` and make the luck wobble look smaller than it is |
| direction | set by the sign of `target_pct`; the live call runs both signs | always short (a bought put), with the long side reported as a control | he tests both and reports both; row 39 fixes the side and keeps the other as a comparison |
| target unit | percent of the entry price (0.3% ≈ 70 points) | 5 index points ≈ 0.021% of spot | his live target is about **14 times larger** than the one he is asking about |
| stop unit | percent, fixed at half the target | 10, 15, 25, 50 points, i.e. target-to-stop 1:2, 1:3, 1:5, 1:10 | his live ratio is 2:1 — the stop is *half* the target, the mirror image of his question |
| time stop | 50 minutes in the live call, default 10 | 15:15 | a 50-minute cap and a 15:15 cap give different win rates on the same entries |
| cost | none | 0.059% futures round trip, and separately 1.5% of premium for the option version | with a 5-point target the cost decides the answer by itself (section 5) |
| train / test split | none; every year is pooled | TRAIN 2015-2019, TEST 2020-2026 | with no split there is no out-of-sample number, so nothing can be checked |
| control | none | a random minute after 10:15, same rules | without a control there is no way to tell the midpoint from any other entry time |
| day filter | none | 09:15-15:30 only, days with at least 300 bars | affects which days are counted, not the shape of the answer |
| option pricing | none; the index is traded directly | a Black-Scholes version off India VIX, 1.5% of premium | 5 points only equals a 1% option move if delta is about 0.5 |

What this table says: the two tests differ on every line except the same-bar rule, and the three differences that change the
answer most are the target size (0.3% against 5 points), the ratio direction (his stop is half his target, not twice it), and
cost.

## 5. The arithmetic the notebook should print, and does not

This is the calculation that answers "how many trades would I have to win". It needs no data at all — it follows from the
target and the stop.

Break-even win rate before cost is `stop / (target + stop)`. After a round-trip cost of `c` points, you pay `c` whether you
win or lose, so the win must cover `target - c` and the loss costs `stop + c`, giving `(stop + c) / (target + stop)`.

Cost: the project's verified NIFTY futures round trip is 0.059% of the index level (NOTES.md entry 32, re-verified
2026-09-15). At 23,400 that is **13.8 points**; at the 2024+ median level of 24,359 it is 14.4 points. The tables below use
13.8.

One row is one target-to-stop ratio. The target is 5 index points in every row.

- **ratio**: target-to-stop, written target first.
- **stop (pts)**: how far against you the trade is allowed to go.
- **break-even win rate, no cost**: the share of trades you must win just to end flat, ignoring costs.
- **break-even win rate, after 13.8 pts cost**: the same thing once a futures round trip is paid on every trade.

| ratio | stop (pts) | break-even win rate, no cost | break-even win rate, after 13.8 pts cost |
|---|---|---|---|
| 1:2 | 10 | 66.7% | 158.7% |
| 1:3 | 15 | 75.0% | 144.0% |
| 1:4 | 20 | 80.0% | 135.2% |
| 1:5 | 25 | 83.3% | 129.3% |
| 1:7 | 35 | 87.5% | 122.0% |
| 1:10 | 50 | 90.9% | 116.0% |

What this table says: with a 5-point target, every ratio from 1:2 to 1:10 needs a win rate above 100% once a normal futures
round trip is paid, which no rule can reach — the trade cannot break even at any win rate.

Worth noticing: the reason is not about skill. The round-trip cost is 13.8 points and the target is 5 points, so the cost is
**2.8 times the whole profit of a winning trade**. The right-hand column is above 100% because a win does not even pay for
its own costs.

**This is not a futures-only problem.** Priced through the option instead, roadmap row 39 charges 1.5% of premium for a round
trip (the same convention file 33 used, its item 10). His target is a 1% premium move. The cost is larger than the target in
that instrument too, so the verdict does not change by buying a put instead of shorting a future.

Two facts from the data put the 5-point target in context. The median one-minute NIFTY bar has a range of **4.60 points**, so
a 5-point target is about the size of a single minute's wiggle; 45.8% of minutes have a range of at least 5 points.

The first hour's range, the level he wants to enter at the middle of, has a median width of **70.4 points** (0.496% of the
index). The midpoint is a real, well-defined level. The problem is the target, not the entry.

**Why a wider stop raises both numbers at once.** A wider stop sits further away, so price reaches the target first more
often, and the win rate you realise goes up. But each loss is bigger, so more wins are needed to pay for one loss, and the win
rate you are required to reach goes up too.

Both columns climb together. That is why "just use a bigger stop" cannot settle the question on its own: what decides it is
whether the realised rate climbs faster than the required one, and the cost column is what makes that impossible here.

## 6. Three concrete edits

**Edit 1. In cell 29, replace the three lines 7155-7157 with the short trade he is actually asking about.** Today they read
`same_pct = 0.3`, `target_pct = i*same_pct`, `stop_loss_pct = i*-(same_pct*0.5)` — a 70-point target with a 35-point stop,
i.e. the stop is *half* the target. He wants the stop to be two to ten times the target.

`query_pattern` takes percentages and computes `entry * (1 + pct/100)`, so express the points as percentages of 23,400 and
leave the function body alone: `target_pct = -0.021` (5 points down) with `stop_loss_pct` looping over
`[0.043, 0.064, 0.107, 0.214]` (10, 15, 25, 50 points up), giving the four ratios 1:2, 1:3, 1:5 and 1:10. Because the ratio
is currently inverted, every number the notebook has printed so far describes the opposite trade.

**Edit 2. In cell 29, subtract a cost of 0.059% of the entry price from every trade before counting it as a win, and print
the break-even win rate `stop / (target + stop)` next to the realised win rate.** Right now the cell prints a realised win
rate with nothing to compare it against, so a 70% win rate looks like success when at 1:2 it is a loss. This is the one
change that turns the output from a statistic into a decision, and section 5 shows it changes the verdict completely.

**Edit 3. In cell 25, add `nifty_df = nifty_df.between_time('09:15','15:30')` after the timestamps are parsed, and drop days
with fewer than 300 one-minute bars.** Cell 25 is the source of `events_df.csv`, so everything downstream inherits whatever
it lets through: short sessions, outage days, and any out-of-hours bars in the raw file. This is what `mclib.py` does for
every other script in the project, and matching it is what makes his Colab numbers comparable with file 39's.

## Can his code, as written, answer his question?

No — for three separate reasons, any one of which is enough.

It does not test the entry he describes: there is no first-hour range and no midpoint anywhere in the notebook.
It tests the inverted ratio: the only live call uses a stop half the size of the target, not twice it.
And it never subtracts cost, which at a 5-point target is the entire answer.

The machinery is sound, though. Cell 25 builds a correct, look-ahead-free per-minute table, and cell 29 walks trades forward
with a conservative same-bar rule and an honest denominator. Pointing that machinery at the 09:15-10:15 midpoint, in points
rather than percent, with cost subtracted, is a small edit rather than a rewrite.

## The three things to take away

1. **The notebook never tested the idea.** Nothing in 29 cells marks the first hour's high and low or its midpoint. The cells
   that made the target look easy (9 to 15) have no stop in them at all, and a target with no stop is always reached
   eventually.

2. **With a 5-point target, cost decides it before the data does.** A futures round trip is 13.8 points — 2.8 times the whole
   profit of a winning trade. Every ratio from 1:2 to 1:10 then needs a win rate above 100%, which is another way of saying
   the trade loses money at every possible win rate. A wider stop does not rescue this; it raises the required win rate just
   as fast as the realised one.

3. **Keep cell 25 and cell 29, delete the rest of that chain.** Cell 23 has genuine look-ahead (the whole day's high on every
   minute), cell 26 crashes before it can return a number, and cell 24 answers 0% instead of raising when given the wrong
   table. Cells 25 and 29 are correct where it is hardest to be correct — no exit on the entry bar, stop assumed first on a
   two-sided bar, one trade per cooldown — and they need three edits, not a rewrite.
