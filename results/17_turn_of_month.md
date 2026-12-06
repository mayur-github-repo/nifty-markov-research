# Step 17 - turn-of-month long in NIFTY: the pre-registered rule, graded

Terms are explained in plain words in GLOSSARY.md (project root).

## What this strategy is, in one paragraph

Turn-of-month (TOM) is the handful of trading days around the end of one month and the start of the next. The claim in the literature is
that the index tends to rise over those days more than on ordinary days. The rule here buys the NIFTY index at the close two sessions before
the month's last session, sells it at the close of the third session of the new month, and stays out of the market until the next month-end.

T-2 and T+3 count trading sessions, not calendar days, from T, the last session of the month. T-2 is two sessions before T; T+3 is the third
session of the new month. Weekends and holidays are skipped. A concrete case, the last event in the file: T was Thu 30 Apr 2026, so the buy
was at the close of Tue 28 Apr 2026 and the sell at the close of Wed 06 May 2026, 8 calendar days later.

Why anyone thinks it works: salaries, pension contributions and fund inflows arrive around month-end and get invested in the first days of
the new month, so there is steady institutional buying then. Etula et al. (2020) document the pattern in the US and Maher and Parikh (2013)
reported it for India, on past data only. Whether it is still there in NIFTY after costs is the question this script answers; the mechanism
is the hypothesis, not a fact.

## How to read in-sample vs out-of-sample here

In-sample means the data used to find or check the rule: here 2000-2014. Any number measured there is flattering, because the rule was
chosen while people were looking at that data. It is shown as a sanity check only: does the code see what the papers saw?

Out-of-sample (OOS) means data the rule never saw while it was being chosen: here 2015 onward, 136 events. Only these numbers count as
evidence, and every pass/fail grade in the Verdict uses OOS numbers alone. Rows marked '1990-1999 (completeness)' are older, thin data kept
for completeness and used for nothing.

## The rule (pre-registered in research/features-that-work.md; printed verbatim, not tuned)

T = last trading session of the calendar month. PRIMARY: buy at the close of T-2, sell at the close of T+3 (5 sessions held: T-1, T, T+1,
T+2, T+3). SECONDARY (robustness only, never switched to): buy close T-4, sell close T+3.

Cost: 0.05% per side = 0.10% per event. Futures carry: shown separately as r x days/365 with r = 6.5% (about 0.09-0.12% per 5-7 calendar-day
event); three columns per table: gross, net of cost, net of cost and carry.

In plain words: 'gross' is what the event made before any cost. 'Net' is after the round-trip cost of buying and selling. 'Carry' is the
extra drag of holding a futures contract instead of the index: a futures price sits above the spot price by roughly the interest rate for
the days held, so a typical event here costs about 0.13%. The backtest is on the spot index; a retail trader would hold futures, so carry is
shown as a third column, never hidden.

SPLIT: in-sample 2000-01-01 to 2014-12-31 (sanity only, one table), OUT-OF-SAMPLE 2015-01-01 to 2026-05-19 (136 events). The OOS numbers are
the verdict. 1990-1999 is shown as a third row for completeness only.

PASS CRITERIA (all four, OOS only; each is graded PASS/FAIL in the Verdict): (i) mean net event return > 0 with t > 2 (plain t-test over
non-overlapping events); (ii) mean event return beats same-length (5-session) blocks starting on random non-window days, count-matched,
bootstrap p < 0.05, 2,000 draws, seed 7; (iii) still positive after deleting the best calendar year; (iv) positive in >= 60% of OOS years.

The statistics in those criteria, in plain words. 'Mean' is the average return per event. The 't-stat' is how many luck-wobbles that average
is away from zero; above 2 is hard to get by luck. A 'bootstrap' re-draws thousands of fake histories from the real data to see what luck
alone produces; its 'p-value' is the share of fake histories that beat the real result, so smaller is better and 0.05 means 1 in 20.

FAIL ACTION: if any of (i)-(iii) fails, TOM is dead for NIFTY at retail costs; stop the calendar search, do not tune the window.

## Data

data/NIFTY 50_day.csv (Kaggle daily), 1990-07-03 to 2026-05-19, 8,720 rows. The close in this file is NSE's OFFICIAL close, which is a
30-minute average of the last half hour, not the last trade. Over a 5-session hold that averaging artifact is a few points on each end and
is checked against the minute file (15:29 close) further down.

Trading calendar: the file's own rows. T = the last row of each calendar month present; 430 month-ends qualify (the partial final month,
ending 2026-05-19, is not a month-end and is dropped). Events whose window runs past either end of the file are dropped: primary rule 430
events kept (0 dropped), secondary rule 430 kept (0 dropped).

Each event belongs to the period of its T. An event with T in December 2014 exits in January 2015 but counts as in-sample.

Caution on the 1990-1999 rows: the early Kaggle data is thin (10 to 23 rows per month; a normal month has 20-22), so 'T-2' and 'T+3' there
can be several calendar days apart from what they mean today. Shown for completeness, not used for any decision.

Carry per event in the OOS period: mean 0.133%, from 0.107% to 0.214% (calendar days from entry close to exit close: 6 to 12, mean 7.4; a
window over a weekend or a holiday costs more). In the thin 1990s rows a window spans up to 37 calendar days, another reason that period is
for completeness only.

## Primary rule (T-2 -> T+3) by period

A row is one period of the data; its numbers are averages over all the month-end events that fall in that period.

- period: which years the events fall in, and whether they are in-sample (flattering) or out-of-sample (the evidence)
- n: how many month-end events the row rests on (a count)
- mean gross %: the average return per event before any cost, as a percent of the money at risk
- mean net %: the same average after the round-trip trading cost, as a percent
- mean net+carry %: the same after cost and after futures carry (the financing drag of holding a futures contract instead of the index
  itself), as a percent
- t (net): t-stat of the net mean: how many luck-wobbles the average is from zero; above 2 is hard to get by luck (no unit)
- hit rate (net>0): how many events made money after cost, written k/n with the percent in brackets

| period                   |   n |   mean gross % |   mean net % |   mean net+carry % |   t (net) | hit rate (net>0)   |
|:-------------------------|----:|---------------:|-------------:|-------------------:|----------:|:-------------------|
| 1990-1999 (completeness) | 114 |         +0.824 |       +0.724 |             +0.569 |     +1.44 | 58/114 (50.9%)     |
| 2000-2014 in-sample      | 180 |         +1.082 |       +0.982 |             +0.850 |     +3.88 | 121/180 (67.2%)    |
| 2015-2026 OUT-OF-SAMPLE  | 136 |         +0.499 |       +0.399 |             +0.266 |     +2.11 | 73/136 (53.7%)     |

What this table says: out-of-sample the rule made +0.399% per event after cost over 136 events, smaller than the in-sample +0.982%; its
t-stat of +2.11 is above the bar of 2.

Worth noticing: the out-of-sample average is 41% of the in-sample one. Shrinkage of this kind is the normal fate of a rule when it moves
from the data it was found on to fresh data; the in-sample number was always going to flatter.

### OUT-OF-SAMPLE detail, primary rule, 2015-01-01 to 2026-05-19

A row is one statistic of the per-event return; the three columns are the same events measured three ways.

- gross: the return before any cost
- net: the return after the round-trip trading cost
- net+carry: the return after cost and after futures carry

The rows:

- n events: how many month-end events the column rests on (a count)
- mean %: the average return per event: add up all the events and divide by n (percent)
- median %: the middle event when all are sorted; half above, half below; not moved by a few huge events (percent)
- sigma (std) %: standard deviation: how spread out single events are around the mean; bigger means noisier (percent)
- se of mean %: standard error: how much the average itself would wobble if history were re-run with different luck; sigma divided by the
  square root of n (percent)
- t: t-stat: the mean divided by its SE, so how many luck-wobbles the average is from zero; above 2 is hard to get by luck (no unit)
- p (two-sided): p-value: the chance that pure luck gives an average at least this far from zero, in either direction; 0.05 means 1 in 20;
  smaller is better (a probability from 0 to 1)
- hit rate (>0): how many events made money, as k/n
- best event % / worst event %: the single largest gain and the single largest loss (percent)
- sum of returns %: all the event returns added up (percent)
- compounded %: what 1 unit invested only during the events grew to, minus 1, so gains earn on gains (percent)

|                  | gross          | net            | net+carry      |
|:-----------------|:---------------|:---------------|:---------------|
| n events         | 136            | 136            | 136            |
| mean %           | +0.499         | +0.399         | +0.266         |
| median %         | +0.460         | +0.360         | +0.235         |
| sigma (std) %    | 2.203          | 2.203          | 2.204          |
| se of mean %     | 0.189          | 0.189          | 0.189          |
| t                | +2.64          | +2.11          | +1.41          |
| p (two-sided)    | 0.0093         | 0.0367         | 0.1615         |
| hit rate (>0)    | 78/136 (57.4%) | 73/136 (53.7%) | 69/136 (50.7%) |
| best event %     | +8.01          | +7.91          | +7.79          |
| worst event %    | -4.58          | -4.68          | -4.83          |
| sum of returns % | +67.8          | +54.2          | +36.2          |
| compounded %     | +90.4          | +66.3          | +38.9          |

What this table says: after cost the average event made +0.399% and the median event +0.360%; they are within one SE of each other, so a few
huge events are not doing the work. The average is +2.11 luck-wobbles from zero; luck alone gives that about 1 time in 27 (p = 0.0367).

Worth noticing: once futures carry is charged as well, the average falls to +0.266% and the t-stat to +1.41, below the bar of 2 (p = 0.1615,
luck gives that about 1 time in 6). The instrument matters.

### In-sample detail, primary rule, 2000-01-01 to 2014-12-31 (sanity only)

This is the period the literature's Indian result (Maher & Parikh 2013) overlaps; it is not evidence for or against the rule, only a check
that the code sees what the paper saw.

A row is one statistic of the per-event return, in-sample; the rows mean the same as in the OOS table above.

- gross: the return before any cost
- net: the return after the round-trip trading cost
- net+carry: the return after cost and after futures carry

|                  | gross           | net             | net+carry       |
|:-----------------|:----------------|:----------------|:----------------|
| n events         | 180             | 180             | 180             |
| mean %           | +1.082          | +0.982          | +0.850          |
| median %         | +1.410          | +1.310          | +1.185          |
| sigma (std) %    | 3.399           | 3.399           | 3.398           |
| se of mean %     | 0.253           | 0.253           | 0.253           |
| t                | +4.27           | +3.88           | +3.36           |
| p (two-sided)    | 0.0000          | 0.0001          | 0.0010          |
| hit rate (>0)    | 123/180 (68.3%) | 121/180 (67.2%) | 121/180 (67.2%) |
| best event %     | +11.56          | +11.46          | +11.32          |
| worst event %    | -9.61           | -9.71           | -9.89           |
| sum of returns % | +194.8          | +176.8          | +152.9          |
| compounded %     | +526.3          | +424.0          | +313.7          |

What this table says: in-sample the rule made +0.982% per event after cost with a t-stat of +3.88, larger than the out-of-sample +0.399%.
This is the flattering number, not evidence; it confirms the code sees the effect the paper described.

## Secondary rule (T-4 -> T+3, the Etula window) by period: robustness only

This rule is reported because the spec asks for it; it is never graded and never adopted, whatever the primary does.

A row is one period of the data, for the 7-session window (buy close T-4, sell close T+3).

- period: which years the events fall in, and whether they are in-sample (flattering) or out-of-sample (the evidence)
- n: how many month-end events the row rests on (a count)
- mean gross %: the average return per event before any cost, as a percent of the money at risk
- mean net %: the same average after the round-trip trading cost, as a percent
- mean net+carry %: the same after cost and after futures carry (the financing drag of holding a futures contract instead of the index
  itself), as a percent
- t (net): t-stat of the net mean: how many luck-wobbles the average is from zero; above 2 is hard to get by luck (no unit)
- hit rate (net>0): how many events made money after cost, written k/n with the percent in brackets

| period                   |   n |   mean gross % |   mean net % |   mean net+carry % |   t (net) | hit rate (net>0)   |
|:-------------------------|----:|---------------:|-------------:|-------------------:|----------:|:-------------------|
| 1990-1999 (completeness) | 114 |         +0.856 |       +0.756 |             +0.544 |     +1.19 | 55/114 (48.2%)     |
| 2000-2014 in-sample      | 180 |         +1.303 |       +1.203 |             +1.018 |     +4.03 | 116/180 (64.4%)    |
| 2015-2026 OUT-OF-SAMPLE  | 136 |         +0.810 |       +0.710 |             +0.525 |     +3.34 | 86/136 (63.2%)     |

What this table says: the 7-session window made +0.710% per event after cost out-of-sample, larger than the primary rule's +0.399%.

Worth noticing: the window that was not chosen did better out of sample. The spec forbids switching to it, and that is the point of pre-
registering: picking the best window after seeing the result is exactly how flattering numbers are made.

## Base rate: 5-session blocks that touch no window (criterion ii)

The base rate is what an ordinary 5-session hold returns when no month-end is involved. Every conditional number must be compared to it: if
the rule only matches the base rate, the calendar told you nothing. A block enters at close j and exits at close j+5; it counts as 'non-
window' when its held sessions j+1..j+5 touch none of the held sessions T-1..T+3 of any month-end.

A row is one period; its numbers describe every ordinary 5-session hold in that period that touches no month-end window.

- period: which years the blocks fall in
- blocks: how many such non-window 5-session blocks exist in the period (a count)
- mean gross %: the average return of an ordinary 5-session hold before cost; the base rate the rule must beat, not zero (percent)
- mean net %: the same average after the same round-trip cost (percent)
- sigma %: standard deviation: how spread out single blocks are around their mean (percent)
- hit rate (gross>0): how many blocks were positive before cost, as k/n

| period                  |   blocks |   mean gross % |   mean net % |   sigma % | hit rate (gross>0)   |
|:------------------------|---------:|---------------:|-------------:|----------:|:---------------------|
| 2000-2014 in-sample     |     1940 |         -0.098 |       -0.198 |     3.752 | 1015/1940 (52.3%)    |
| 2015-2026 OUT-OF-SAMPLE |     1450 |         +0.078 |       -0.022 |     2.282 | 791/1450 (54.6%)     |

What this table says: an ordinary 5-session hold out-of-sample returned +0.078% before cost and -0.022% after, so the bar the rule must
clear is +0.078%, not zero; the rule's +0.499% gross is larger than that.

The bootstrap for criterion (ii): 2,000 fake histories, seed 7. Each one picks 136 OOS non-window blocks at random (the same block may be
picked twice) and averages them, so it shows what an average of 136 ordinary holds looks like by luck. Because every block is 5 sessions,
cost is identical on both sides, so comparing gross to gross is the same test as net to net.

Result: the real events averaged +0.499% gross. Fake histories that reached at least that: 37/2000 (1.8%), so the one-sided bootstrap p is
0.0185 (one-sided: we only ask whether luck reaches this high, not this far in either direction). The fake histories averaged +0.087%; nine
in ten fell between -0.242% and +0.411%.

## Per year, primary rule, OUT-OF-SAMPLE (criteria iii and iv)

2026 is partial (4 events) and is counted as a year in (iv).

A row is one calendar year (of T) in the out-of-sample period.

- year: the calendar year of T, the month's last session
- n events: how many month-ends fell in that year (a count; 12 for a full year)
- mean gross %: the average return per event before cost, as a percent
- mean net %: the average return per event after the round-trip cost, as a percent
- hit rate (net>0): how many of the year's events made money after cost, as k/n
- total net %: the year's event returns added up, after cost, as a percent
- total net+carry %: the same total after cost and futures carry, as a percent

|   year |   n events |   mean gross % |   mean net % | hit rate (net>0)   |   total net % |   total net+carry % |
|-------:|-----------:|---------------:|-------------:|:-------------------|--------------:|--------------------:|
|   2015 |         12 |         +0.219 |       +0.119 | 5/12 (41.7%)       |         +1.43 |               -0.15 |
|   2016 |         12 |         +0.811 |       +0.711 | 5/12 (41.7%)       |         +8.54 |               +7.02 |
|   2017 |         12 |         +0.484 |       +0.384 | 7/12 (58.3%)       |         +4.60 |               +3.04 |
|   2018 |         12 |         -0.820 |       -0.920 | 4/12 (33.3%)       |        -11.04 |              -12.62 |
|   2019 |         12 |         -0.100 |       -0.200 | 5/12 (41.7%)       |         -2.41 |               -4.04 |
|   2020 |         12 |         +1.159 |       +1.059 | 7/12 (58.3%)       |        +12.71 |              +11.11 |
|   2021 |         12 |         +1.690 |       +1.590 | 10/12 (83.3%)      |        +19.08 |              +17.51 |
|   2022 |         12 |         +1.278 |       +1.178 | 8/12 (66.7%)       |        +14.13 |              +12.53 |
|   2023 |         12 |         +1.302 |       +1.202 | 8/12 (66.7%)       |        +14.42 |              +12.84 |
|   2024 |         12 |         -0.171 |       -0.271 | 8/12 (66.7%)       |         -3.26 |               -4.82 |
|   2025 |         12 |         -0.087 |       -0.187 | 4/12 (33.3%)       |         -2.24 |               -3.86 |
|   2026 |          4 |         -0.337 |       -0.437 | 2/4 (50.0%)        |         -1.75 |               -2.35 |

What this table says: 7/12 (58.3%) out-of-sample years were positive after cost; the best year was 2021 (+19.08%) and the worst 2018
(-11.04%).

Worth noticing: 3/3 of the most recent years (2024-2026) were negative after cost. The gain sits in the middle of the period, not at its
end.

Best OOS year by total net return: 2021 (+19.08% over 12 events). Without it: n = 124, mean net +0.283%, mean net+carry +0.151%, t (net) =
+1.46.

Years with positive total net return: 7/12 (58.3%); the 60% bar is 8/12. On complete calendar years only (dropping the 2026 stub): 7/11
(63.6%), which would pass; the grade below keeps the count declared before the run, 2026 included.

### Per year, primary rule, in-sample and earlier (for the record)

These are the years before the out-of-sample period. This is the record of where the in-sample mean came from, not a second sanity check;
nothing here is graded.

A row is one calendar year (of T) before the out-of-sample period; same columns as the table above.

- year: the calendar year of T, the month's last session
- n events: how many month-ends fell in that year (a count; 12 for a full year)
- mean gross %: the average return per event before cost, as a percent
- mean net %: the average return per event after the round-trip cost, as a percent
- hit rate (net>0): how many of the year's events made money after cost, as k/n
- total net %: the year's event returns added up, after cost, as a percent
- total net+carry %: the same total after cost and futures carry, as a percent

|   year |   n events |   mean gross % |   mean net % | hit rate (net>0)   |   total net % |   total net+carry % |
|-------:|-----------:|---------------:|-------------:|:-------------------|--------------:|--------------------:|
|   1990 |          6 |         -1.174 |       -1.274 | 2/6 (33.3%)        |         -7.65 |               -9.02 |
|   1991 |         12 |         +1.158 |       +1.058 | 7/12 (58.3%)       |        +12.70 |              +10.74 |
|   1992 |         12 |         +0.789 |       +0.689 | 5/12 (41.7%)       |         +8.26 |               +5.77 |
|   1993 |         12 |         +1.776 |       +1.676 | 8/12 (66.7%)       |        +20.11 |              +18.11 |
|   1994 |         12 |         -0.296 |       -0.396 | 4/12 (33.3%)       |         -4.75 |               -6.61 |
|   1995 |         12 |         +0.586 |       +0.486 | 7/12 (58.3%)       |         +5.83 |               +4.19 |
|   1996 |         12 |         +0.197 |       +0.097 | 4/12 (33.3%)       |         +1.16 |               -0.43 |
|   1997 |         12 |         +2.452 |       +2.352 | 8/12 (66.7%)       |        +28.23 |              +26.57 |
|   1998 |         12 |         -0.266 |       -0.366 | 6/12 (50.0%)       |         -4.39 |               -5.92 |
|   1999 |         12 |         +2.021 |       +1.921 | 7/12 (58.3%)       |        +23.05 |              +21.47 |
|   2000 |         12 |         +0.842 |       +0.742 | 6/12 (50.0%)       |         +8.90 |               +7.35 |
|   2001 |         12 |         -0.249 |       -0.349 | 6/12 (50.0%)       |         -4.18 |               -5.73 |
|   2002 |         12 |         +0.483 |       +0.383 | 7/12 (58.3%)       |         +4.59 |               +3.01 |
|   2003 |         12 |         +2.987 |       +2.887 | 11/12 (91.7%)      |        +34.64 |              +33.05 |
|   2004 |         12 |         +1.376 |       +1.276 | 8/12 (66.7%)       |        +15.31 |              +13.76 |
|   2005 |         12 |         +2.580 |       +2.480 | 11/12 (91.7%)      |        +29.77 |              +28.18 |
|   2006 |         12 |         +1.511 |       +1.411 | 9/12 (75.0%)       |        +16.93 |              +15.40 |
|   2007 |         12 |         +0.460 |       +0.360 | 6/12 (50.0%)       |         +4.32 |               +2.66 |
|   2008 |         12 |         +0.107 |       +0.007 | 6/12 (50.0%)       |         +0.08 |               -1.54 |
|   2009 |         12 |         +1.405 |       +1.305 | 8/12 (66.7%)       |        +15.66 |              +13.97 |
|   2010 |         12 |         +1.455 |       +1.355 | 10/12 (83.3%)      |        +16.26 |              +14.73 |
|   2011 |         12 |         +0.860 |       +0.760 | 8/12 (66.7%)       |         +9.12 |               +7.51 |
|   2012 |         12 |         +1.186 |       +1.086 | 9/12 (75.0%)       |        +13.03 |              +11.53 |
|   2013 |         12 |         +0.264 |       +0.164 | 8/12 (66.7%)       |         +1.97 |               +0.36 |
|   2014 |         12 |         +0.966 |       +0.866 | 8/12 (66.7%)       |        +10.39 |               +8.70 |

What this table says: 21/25 (84.0%) of these years were positive after cost; in the in-sample years alone, 14/15 (93.3%), against 7/12
(58.3%) out-of-sample.

## The daily shape around the month-end: T-8 to T+3

This table asks which single sessions around the month-end carry the return. Etula's US shape is negative on T-8..T-4 and positive on
T-3..T+3; the held sessions here are T-1..T+3. For scale, an ordinary day's mean return is +0.042% OOS (2,818 days) and +0.058% in-sample
(3,740 days).

A row is one session counted from T (T-1 is the session before the month's last session, T+1 the first session of the new month); OOS
columns first, then in-sample.

- position: the session, counted in trading sessions from T
- OOS mean %: the average close-to-close return of that session over the out-of-sample months (percent)
- OOS se %: standard error of that average: how much it would wobble with different luck (percent)
- OOS n: how many out-of-sample months the average rests on (a count)
- IS mean %: the same average over the in-sample months (percent)
- IS se %: its standard error (percent)
- IS n: how many in-sample months (a count)

| position   |   OOS mean % |   OOS se % |   OOS n |   IS mean % |   IS se % |   IS n |
|:-----------|-------------:|-----------:|--------:|------------:|----------:|-------:|
| T-8        |       -0.140 |      0.071 |     136 |      -0.067 |     0.121 |    180 |
| T-7        |       +0.049 |      0.087 |     136 |      -0.010 |     0.114 |    180 |
| T-6        |       -0.066 |      0.127 |     136 |      -0.055 |     0.121 |    180 |
| T-5        |       +0.027 |      0.080 |     136 |      -0.164 |     0.103 |    180 |
| T-4        |       -0.136 |      0.097 |     136 |      +0.153 |     0.135 |    180 |
| T-3        |       +0.202 |      0.074 |     136 |      +0.116 |     0.100 |    180 |
| T-2        |       +0.110 |      0.082 |     136 |      +0.100 |     0.108 |    180 |
| T-1        |       +0.128 |      0.079 |     136 |      +0.093 |     0.103 |    180 |
| T          |       +0.064 |      0.089 |     136 |      +0.364 |     0.116 |    180 |
| T+1        |       +0.178 |      0.101 |     136 |      +0.309 |     0.122 |    180 |
| T+2        |       +0.022 |      0.094 |     136 |      +0.275 |     0.109 |    180 |
| T+3        |       +0.112 |      0.103 |     136 |      +0.033 |     0.097 |    180 |

What this table says: out-of-sample the strongest single session is T-3 (+0.202%), and the five held sessions average +0.101% a day against
+0.042% for an ordinary day.

Worth noticing: the sessions that carried the in-sample effect are not the ones carrying it out-of-sample. In-sample the three strongest
were T, T+1, T+2 (averaging +0.316%); out-of-sample those same three average +0.088%, below the held sessions together. The OOS gain is
spread thinly and evenly over the window rather than sitting in a spike.

## Compounding and drawdown, primary rule, 2015-01-01 onward

Compounding means each event's gain or loss is applied to the running total, so gains earn on gains. Drawdown is the largest fall from a
peak to a later trough in that running total: the worst stretch you would have had to sit through. For reference only, buy-and-hold of the
index over the same dates returned +185.1%; that is a different exposure (in the market every day, not 680 sessions).

A row is one way of measuring the return; each row is the equity line built by compounding the OOS events one after another, flat between
events.

- return measure: gross, net of cost, or net of cost and carry
- n events: how many events were compounded (a count)
- sessions in market: n events x 5 sessions held (a count of trading sessions)
- compounded %: what 1 unit grew to over all the events, minus 1 (percent)
- per year %: the compounded result spread evenly over the 11.4 calendar years of the period (percent per year)
- max drawdown %: the largest fall from a peak to a later trough of the equity line; more negative is worse (percent)
- worst event %: the single worst event (percent)

| return measure   |   n events |   sessions in market |   compounded % |   per year % |   max drawdown % |   worst event % |
|:-----------------|-----------:|---------------------:|---------------:|-------------:|-----------------:|----------------:|
| gross            |        136 |                  680 |         +90.45 |        +5.82 |           -17.65 |           -4.58 |
| net              |        136 |                  680 |         +66.32 |        +4.57 |           -19.94 |           -4.68 |
| net+carry        |        136 |                  680 |         +38.94 |        +2.93 |           -23.04 |           -4.83 |

What this table says: after cost, 1 unit grew +66.32% over 11.4 years, +4.57% a year, with a worst fall of -19.94% along the way; after
carry as well, +38.94% in total.

Worth noticing: buy-and-hold (+185.1%) beat the rule (+66.32% net) over the same dates. The rule is in the market only 680/2818 (24.1%) of
the sessions; it is a claim about when the index's gain arrives, not a way to beat holding the index.

Where the index's gain fell: adding up simple daily returns, the OOS windows hold +68 of the period's +120 percentage points in 680/2818
(24.1%) of the sessions; in-sample the windows held +195 of +218 points in 900/3740 (24.1%) of the sessions. The in-sample concentration is
the effect the literature describes; the OOS number is what is left of it.

How many events a t-stat of 2 needs, from the observed OOS sigma of 2.203% per event: n = (2 x sigma / mean)^2. At the spec's target mean of
0.50% that is 78 events (OOS has 136). At the observed net mean of +0.399% it is 122 events (10 years of month-ends).

## Cross-check: the same events priced at the last minute bar instead of the official close

The same 135 OOS events (of 136; the rest have an entry or exit day missing or flagged invalid in the minute file, whose valid days run
2015-01-09 to 2026-05-14) are priced twice: with the official 30-minute-average close from the daily file, and with the 15:29 minute-bar
close you could actually trade. A small difference means the averaging artifact does not matter for a 5-session hold.

A row is one definition of the closing price; both rows use the same events.

- close used: which closing price the events were priced at
- n: how many month-end events the row rests on (a count)
- mean gross %: the average return per event before any cost, as a percent of the money at risk
- mean net %: the same average after the round-trip trading cost, as a percent
- mean net+carry %: the same after cost and after futures carry (the financing drag of holding a futures contract instead of the index
  itself), as a percent
- t (net): t-stat of the net mean: how many luck-wobbles the average is from zero; above 2 is hard to get by luck (no unit)
- hit rate (net>0): how many events made money after cost, written k/n with the percent in brackets

| close used                            |   n |   mean gross % |   mean net % |   mean net+carry % |   t (net) | hit rate (net>0)   |
|:--------------------------------------|----:|---------------:|-------------:|-------------------:|----------:|:-------------------|
| official (daily file, 30-min average) | 135 |         +0.489 |       +0.389 |             +0.257 |     +2.05 | 72/135 (53.3%)     |
| tradeable (minute file, 15:29 bar)    | 135 |         +0.465 |       +0.365 |             +0.232 |     +1.94 | 71/135 (52.6%)     |

What this table says: pricing at the tradeable close changes the average by -0.025% per event and the t-stat from +2.05 to +1.94; that is
small next to the +0.389% average, so the official-close artifact does not change the picture.

Worth noticing: the t-stat sits so close to the bar of 2 that the choice of closing price moves it across (+2.05 vs +1.94). A result that
thin should be read as 'borderline', not as 'proven'.

Per-event difference (tradeable minus official): mean -0.0248%, largest absolute 0.467%.

## Verdict (OUT-OF-SAMPLE, primary rule)

Each gate below is one of the four pre-registered pass criteria, graded on the out-of-sample events only. The plain sentence is the finding;
the numbers in brackets are the same thing said in statistics.

1. Gate 1 (criterion i) asked whether the average event made money after costs by more than luck would explain. It made +0.399% per event
   across 136 events. The luck wobble (SE) is 0.189%, so the average is +2.11 wobbles from zero (the t-stat); luck alone would give a result
   this far from zero about 1 time in 27 (two-sided p = 0.037). The bar is an average above zero and a t-stat above 2: PASS. After futures
   carry as well, the average is +0.266%.

2. Gate 2 (criterion ii) asked whether the events beat an ordinary 5-session hold, not just zero. Ordinary non-window blocks averaged
   +0.078% (1,450 blocks); the events averaged +0.499%, both before cost. Of 2,000 fake histories built from ordinary blocks, 37/2000 (1.8%)
   reached the events' average, a bootstrap p of 0.0185. The bar is p below 0.05: PASS.

3. Gate 3 (criterion iii) asked whether one lucky year is doing all the work. The best year was 2021 (+19.08% after cost). Without it the
   remaining 124 events still average +0.283% after cost, +1.46 wobbles from zero. The bar is an average above zero: PASS.

4. Gate 4 (criterion iv) asked whether the rule made money in most years, not only in total. 7/12 (58.3%) out-of-sample years ended positive
   after cost (the 2026 stub of 4 events counts as a year, as declared before the run). The bar is 60%, which here means 8/12: FAIL.

5. Gates 1-3 pass and gate 4 fails. The fail action does not fire (it needs a fail in gates 1-3), so the rule is not stopped, but it did not
   make money in enough separate years; that caveat travels with any use of it.

6. Scale: the papers led us to expect +0.4 to +0.6% per event above an ordinary hold. The observed OOS excess over the base rate is +0.421%
   per event, gross, which is inside that range.

7. Margins, read before using any of this: the t-stat of +2.11 clears the bar of 2 by +0.11. After carry it is +1.41 (p = 0.16; luck gives
   that about 1 time in 6). Without 2021 it is +1.46. 2 of these three t-stats are below 2, so the result is thin.

8. Recency: the last 28 events (2024-2026) average -0.259% after cost (14/28 (50.0%) positive), smaller than the whole-period +0.399%. The
   effect is in the OOS record as a whole, not in its recent years.

9. Shape: the three sessions that carried the in-sample effect (T, T+1, T+2) average +0.088% a day out-of-sample against +0.101% for the
   five held sessions together (position table above); the OOS window's daily means are small and even, not a spike.

### The three things to take away

1. Out-of-sample, the rule made +0.40% per event after cost over 136 events, 2.1 luck-wobbles above zero, and beat an ordinary 5-session
   hold in 98% of fake histories; gates 1-3 pass, so the effect is real but thin.

2. Once futures carry is charged the average falls to +0.27% per event with a t-stat of +1.41, below the bar of 2; whether this is tradeable
   depends on the instrument, not the calendar.

3. It was positive in 7/12 (58.3%) years (gate 4 FAIL) and the last 28 events averaged -0.26% after cost, smaller than the whole record; do
   not count on it in any single year.
