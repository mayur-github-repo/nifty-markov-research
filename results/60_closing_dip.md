Does selling the at-the-money straddle at 15:00 and buying it back at 15:15 or 15:29 make money after cost, on months no test had read? YES.

Does selling the call on the 15:00 selling signal? NO.

On the test capital at the risk-managed size, 5 lots of 65, row 60's 15:00-to-15:29 ordinary-day sale earns about Rs 15,193 a month on the graded months; worst losing run on record Rs 28,680 (3% of capital).

The caveat, in plain words: on real bid and ask quotes, which reach only to about 15:28, the 15:00-to-close sale on ordinary days kept Rs
+83 a lot a day (t 1.04, 63 days, row 62), and no quote data covers the last minute, where much of the fall happens. The owner's
results/close_spread_log.csv or a one-lot live trial settles it.

# Rows 60 and 61 - the closing dip, graded on months no test had read

Terms are explained in GLOSSARY.md; new ones are glossed where they first appear. Every rupee figure is after the discount broker's charges and the
bid-ask spread row 62 measured on NSE's quotes, per lot of 75 units unless it says otherwise.

What was tested. Selling the at-the-money straddle (a call plus a put at the strike nearest the index) at the 15:00 close and buying it back
at 15:15 or at 15:29, on 143 trading days no test here had read: January to 2 July 2025 and 1-24 July 2026, in the broker Dhan's one-minute
records. And selling the call alone on row 51's 15:00 selling signal.

What happened. On ordinary days the sale held to 15:29 made Rs +209 a day after charges and the measured half-spread (half the gap between
the best buying and selling quotes, paid on every order; about Rs 0.09 a unit here). That is more than the Rs +179 of 2020-24, and its
t-stat is +3.34 (the luck-wobble: how many times bigger the average is than the amount chance alone moves it). Bought back at 15:15 it lost
Rs 110 a day.

What it means. Row 60 PASSES its registered gate, a t above 2.5 on the months no test had read, on the 15:00-to-15:29 ordinary-day sale; the
dip came back at about its old size, all of it after 15:15. Row 61 fails: the sold call lost Rs 37 a trade (t -0.36).

The caveat stands beside the pass: the pass rests on minute closes, and the quotes that confirm the dip end about a minute and a half before
the close, so the last minute is the part no quote has yet measured.

## The rules, as registered (rows 60 and 61, printed as written)

```
ROADMAP ROWS 60 AND 61, AS REGISTERED 2026-10-01 BEFORE ANY DATA THEY ARE GRADED ON WAS READ (printed in the report as written)
| 60 | THE LAST-HALF-HOUR DECAY (seen in row 56 on 2020-2024: after 15:00 an at-the-money option sheds time value
about 24 times faster than an even spread over the day would; registered 2026-10-01 before any trade on it was tested;
data column corrected the same day, before any data was read, because its first wording wrongly said the workbook had
never been used after 15:00) | sell the at-the-money call and put, strike nearest the index at 15:00, at the 15:00
close; buy both back at the 15:15 close (intraday margin) and, as a separate cell, at the 15:29 close (carry-forward
margin); ordinary days and expiry days kept apart, so four cells; the same sold at the 15:01 close as a sensitivity;
the same 15-minute sale at 10:30 and at 13:00 reported beside it, not graded, to show whether the fall belongs to the
close | GRADED only on months no test has read at the minute level: 2025-01-01 to 2025-07-02 and 2026-07-01 to
2026-07-24 in rahultr1's Dhan one-minute file (at-the-money +-10 strikes, 1.88 GB; download waits for the owner's
yes). Reported beside it, not graded: the 2020-2024 Kaggle chains, where the decay was found (in-sample), and the
workbook 2025-07-03 to 2026-06-30, PARTLY SEEN, because row 51 bought single options at its 15:00 close and held them
to 15:15 there, and it holds only the 09:15 strike | the untouched months decide | The discount broker charges on each leg plus
half-spreads of Rs 0.25, 0.50 and 1.00 per leg per side, with the break-even spread; the buy-back also shown at a FULL
spread, in case late prints sit at the bid while brokers close intraday positions | any of the four cells makes money
after cost at the Rs 0.50 half-spread with t above 2.5, the bar for four tries, on the untouched months | not run |
PROPOSED |
| 61 | THE 15:00 PATTERN AS A SOLD CALL (registered 2026-10-01 from row 56's diagnosis, before any sold-call result
was computed; corrected the same day, before any data was read, to grade it on untouched months) | row 51's frozen
signal unchanged: the 15:00 close at or below the 14:45 close; SELL the at-the-money call at the 15:01 close, the
first price a real order gets after seeing the signal; buy it back at the close of the minute the INDEX first moves
0.12% of the 15:01 close either way (a minute touching both counts as the stop), or at the 15:15 close; the 15:00
close entry as a reference; control: the at-the-money put sold after a rise | GRADED on the same untouched months as
row 60. Reported beside it, not graded: the 2020-2024 Kaggle chains (in-sample, since the decay that motivates the
sale was measured there) and the workbook (partly seen: row 51 bought the put on these same signals there) | the
untouched months decide | The discount broker charges plus the same three half-spreads, with the break-even spread | the 15:01
sale makes money after cost at the Rs 0.50 half-spread with t above 2 on the untouched months | not run | PROPOSED |

THE MEASUREMENTS (expand rows 60 and 61 as research/agent-briefs/rows60-61_closing_dip.md words them; fixed before any
15:00-to-15:29 change was computed on a Dhan month; printed in the report as written)
    samples    GRADED: the Dhan file (dhan_loader.py), 2025-01-01 to 2025-07-02 and 2026-07-01 to 2026-07-24, the months
               no test has read at the minute level. PARTLY SEEN, beside: the same file, 2025-07-03 to 2026-06-30 (row 51
               bought single options at the 15:00 close and held them to 15:15 on a workbook covering these months).
               DISCOVERY, beside, in-sample: the Kaggle chains 2020-01-01 to 2024-10-31 (option_chain_loader.py).
               Left out: 2025-10-21, the Diwali Muhurat special session (13:45 start), as row 56 left out Muhurat days.
    contracts  the nearest weekly expiry, which on expiry day is that day's: Dhan expiry_code 1, matched to NSE's daily
               records day by day (the validation below). An expiry day is a day on which that contract expires.
    clock      every file here stamps a bar at the START of its minute, India time: "the HH:MM close" is the last trade
               of the bar stamped HH:MM. Dhan's UTC stamps are converted (03:45 UTC = 09:15 India).
    index      data/NIFTY 50_minute.csv on any day it holds every minute a rule needs (10:30, 10:45, 10:59, 13:00, 13:15,
               13:29, 14:45, 15:00-15:29); it ends 2026-05-15 at 13:20, so later days (2026-05-15 to 2026-06-30, partly
               seen, and all of 2026-07, graded) use Dhan's own spot_price, one value a minute. Spot has no high or low,
               so on those days row 61's levels are judged on minute closes and a minute cannot touch both levels.
    prices     traded minutes only: a Dhan bar with zero volume is a copy of an earlier trade and is never used as a
               price (on the Kaggle chains a bar exists only for a minute that traded, so the rule is the same).
    strike     the discovery peek's own rule, imported from 60_peek_close_dip.py (nearest_pair): of the strikes within
               100 points of the index close at the entry minute, the nearest whose call and put BOTH traded in the
               entry minute and in the exit minute; a tie goes to the lower strike. Tracked by its strike_price, never by
               Dhan's ATM label. Row 61 uses the same rule for its one leg. A day with no such strike is dropped, counted.
    row 60     SELL the call and the put at the entry close, BUY both back at the exit close, one lot of 75 each.
               Graded, four cells: 15:00 to 15:15 and 15:00 to 15:29, ordinary days and expiry days apart.
               Sensitivity: the same sold at the 15:01 close (strike nearest the 15:01 index). Beside, not graded: the
               same 15-minute (and 29-minute) sale at 10:30 and at 13:00, the peek's time-of-day control.
    row 61     SIGNAL: the index's 15:00 close at or below its 14:45 close (a tie counts as below, row 51's convention).
               SELL the call at the 15:01 close (strike nearest the 15:01 index). Levels 0.12% of the 15:01 index close
               above and below; scan the index from the 15:02 bar; buy back at the close of the first minute whose high
               reaches the upper level or whose low reaches the lower, a minute reaching both counting as the stop (the
               upper level, for a sold call); else at the 15:15 close. Reference: the same entered at the 15:00 close,
               levels 0.12% of the 15:00 close, scanned from 15:01. Control: the put sold after a rise (15:00 close
               above the 14:45 close), its stop the lower level. Graded: the 15:01 sale on all signal days together.
    cost       costs.option_round_trip(75 x sale price, 75 x buy-back price) on each leg, sold to open, the discount broker (the
               only cost source), plus a half-spread h per unit per leg per side: 2 legs x 2 sides x 75 x h = 300h a
               straddle, 150h a single option; h = Rs 0.25, 0.50 (the registered basis) and 1.00. Row 60's buy-back at a
               FULL spread: Rs 0.50 in and Rs 1.00 out, Rs 225 a straddle. Break-even half-spread = the average after
               charges and before any spread, divided by 300 (150 for one option).
    t          the luck-wobble: mean / (sd / sqrt(days)), one trade a day per cell.
    GATES      row 60 passes if any of its four graded cells makes money after cost at the Rs 0.50 half-spread with t
               above 2.5 on the graded months; row 61 passes if the 15:01 sale does so with t above 2.
    POWER      printed BEFORE any graded profit is computed: for each graded cell, the smallest average that clears its
               bar, bar x the discovery sample's sd / sqrt(graded days), and the t the discovery-sized effect would give
               on the graded day count. The graded day counts are counts of days with prices, not of results.
    path       descriptive: the 15:00 straddle's value at 15:05, 15:10, 15:15, 15:20, 15:25, 15:27, 15:28 and 15:29 minus
               its 15:00 value, per lot of 75, median over days, ordinary and expiry days apart; carried prices allowed
               (each contract's last trade, as the peek's part 2 with fill=True); strike nearest the 15:00 index with a
               price at every mark.
    lot        75 units in every table, the discovery peek's lot. Sizing uses 65, the lot from January 2026: rupee
               results x 65/75, exact because the discount broker charges and the half-spread are both proportional to units.
    sizing     the test capital. Margin: Rs 1,97,612 a lot of 65 for a short at-the-money straddle and Rs 1,66,935 for one
               short option (exchange SPAN plus exposure, 18 Sep 2026, row 50's report via marketcalls.in), the same
               figure for the 15:15 (intraday) and 15:29 (carry-forward) cells. All-in = the most lots the margin
               allows; risk-managed = the most lots whose worst losing run on the WHOLE record (discovery, partly seen
               and graded days in date order, the longest history there is) stays at or under 20% of capital. Profit
               per month = the graded months' total / 6.8 months (207 calendar days).

VALIDATION BAR (the file is used only if all four hold; set after a first look at the daily match rates and before any
15:00-to-15:29 change was computed on any Dhan month; the brief registered the checks but no pass mark)
    (1) expiry_code 1 is the nearest NSE weekly expiry on every day, and that day's own contract on every expiry day.
    (2) Dhan's day open equals NSE's on at least 99% of contract-days, and its 15:29 close is within 1% of NSE's last
        trade on at least 80%, with an average gap at the money under Rs 0.10 a unit, in each Dhan window.
    (3) Dhan's spot_price is within 1 point of the index file's close at 15:00 and at 15:29 on at least 95% of days.
    (4) spot_price matches the index best at the SAME stamp (not one minute either side), so bars are stamped at the
        opening minute; and every zero-volume bar is flat (open = high = low = close), i.e. a copy, not a price.
```

Disclosure. While the loader was being built, its self-test printed one graded day's at-the-money closes (2025-03-03 at 15:00, 15:15 and
15:29) before any trade was computed. The rules above were already fixed, so nothing could be changed by it, and that day is graded like
every other.

## Is the Dhan file sound? Validation, done before any trade

Source: data/options/kaggle_rahultr1/dhan_historical_options_1min_20260725.csv, 1,884,958,465 bytes, 15,504,535 rows, uploaded to Kaggle by
rahultr1 from the broker Dhan's data service; licence unknown, private research only. Read through dhan_loader.py, which keeps only the
nearest weekly expiry.

What the file is. 387 trading days, 2025-01-01 to 2026-07-24, three expiries a day (expiry_code 1, 2, 3), 21 strikes each: the at-the-money
one and 10 either side, re-picked every minute. Codes 2 and 3 carry rows from other indices (spot near 51,000 or 12,000, strikes off the
50-point grid, 97,580 duplicate strike-minutes in code 3), so only code 1 is used; it has none of these.

One row is one of the four checks the brief set; the bar is the mark the file had to clear, written down after a first look at the match
rates and before any 15:00-to-15:29 change was computed.

- check: the question asked of the file
- compared: what was set against what, and how many
- result: what the comparison found
- bar: the mark it had to reach
- passes: yes or NO

| check                                   | compared                                                                   | result                                                                                                                                                        | bar                                                                                                 | passes   |
|:----------------------------------------|:---------------------------------------------------------------------------|:--------------------------------------------------------------------------------------------------------------------------------------------------------------|:----------------------------------------------------------------------------------------------------|:---------|
| (1) which expiry is code 1              | 387 days, each code's first and last trades matched to NSE's daily records | the nearest NSE weekly on 387 of 387 days; that day's own contract on 82 of 82 expiry days (codes 2 and 3: the second and third expiry on 387 and 387 of 387) | every day                                                                                           | yes      |
| (2) Dhan's day against NSE's daily file | 12,792 contract-days present all day                                       | see the next table                                                                                                                                            | open exact on 99%; 15:29 close within 1% of NSE's last trade on 80%; gap at the money under Rs 0.10 | yes      |
| (3) Dhan's spot against the index file  | 337 days at 15:00, 337 at 15:29 (2025-01-01 to 2026-05-14)                 | within 1 point on 96.7% and 97.9%; equal on 89.3% and 95.8%                                                                                                   | within 1 point on 95%                                                                               | yes      |
| (4a) the bar stamp                      | 126,676 minutes in both files                                              | spot equals the index close at the same stamp on 90.0%, one minute earlier on 0.4%, one minute later on 0.4%                                                  | best at the same stamp                                                                              | yes      |
| (4b) zero-volume bars                   | 114,638 code-1 bars (1.9%)                                                 | 100% flat; 93.4% repeat the same strike's previous traded close (of the 99% that have one that day); never used as a price                                    | all flat                                                                                            | yes      |

What this table says: the file passes all four checks: code 1 is always the nearest weekly expiry, its bars are stamped like every other
file here, and a zero-volume bar is a copy that is never used.

One row is one window of the Dhan file, and, for the 15:29 close only, two other recordings beside it. Each contract-day is one option on
one day, inside Dhan's 21-strike window all day, set against NSE's own daily record.

- Dhan window: which months, or which other recording
- contract-days: how many were compared
- day open, exact: share whose first trade equals NSE's official open to the tick (Rs 0.05)
- day high, exact: share whose highest traded price equals NSE's high to the tick
- day low, exact: share whose lowest traded price equals NSE's low to the tick
- 15:29 close = NSE last trade, exact: share whose 15:29 bar close equals NSE's last traded price of the day
- 15:29 close within 1% of NSE last: the same, allowing a 1% gap
- at the money: average gap, Rs a unit: the 15:29 close minus NSE's last trade, averaged over the strike nearest the 15:00 index; rupees a unit
- at the money: contract-days: how many at-the-money calls and puts that average uses

| Dhan window                             |   contract-days |   day open, exact |   day high, exact |   day low, exact |   15:29 close = NSE last trade, exact |   15:29 close within 1% of NSE last |   at the money: average gap, Rs a unit |   at the money: contract-days |
|:----------------------------------------|----------------:|------------------:|------------------:|-----------------:|--------------------------------------:|------------------------------------:|---------------------------------------:|------------------------------:|
| graded 2025-01 to 07-02                 |           4,098 |            100.0% |             99.9% |            99.4% |                                 48.1% |                               84.4% |                                 +0.046 |                           243 |
| partly seen                             |           8,101 |            100.0% |             63.6% |            66.6% |                                 57.7% |                               90.7% |                                 +0.066 |                           474 |
| graded 2026-07                          |             593 |            100.0% |             36.3% |            45.0% |                                 53.5% |                               88.7% |                                 -0.082 |                            34 |
| discovery chains, Kaggle, 2024 (beside) |           6,188 |                 - |                 - |                - |                                 54.7% |                               78.6% |                                      - |                             - |
| the 2025-26 workbook (beside)           |             649 |                 - |                 - |                - |                                 97.1% |                               99.8% |                                      - |                             - |

What this table says: every contract's day open matches NSE, so these are the right contracts; Dhan's 15:29 close is NSE's last trade on
about half the contract-days, as often as the discovery chains' own 15:29 close is, and the gaps fall both ways.

Worth noticing: from December 2025 Dhan's highs and lows miss the day's extreme trades on most contract-days (its high is below NSE's on 64%
a month on average, against at most 2.6% before November 2025), as if the later bars were built from sampled prices. No rule here uses an
option's high or low.

One row is one price or price change that both Dhan and the 2025-26 workbook recorded for the same contract on the same partly-seen day; the
workbook holds one strike a day, the 09:15 one.

- what is compared: which close, or which change in the call-plus-put value
- contract-days: how many options (for a change: how many days with both the call and the put in both files)
- equal to the tick: share on which the two recordings give the same price
- within Rs 0.50 a unit: share within half a rupee
- average, Dhan minus workbook: the average gap; rupees a unit for a close, rupees a lot of 75 for a change
- luck-wobbles of that average: the gap's t-stat: how many times chance alone would move it

| what is compared                      |   contract-days |   equal to the tick |   within Rs 0.50 a unit |   average, Dhan minus workbook |   luck-wobbles of that average |
|:--------------------------------------|----------------:|--------------------:|------------------------:|-------------------------------:|-------------------------------:|
| one option's 15:00 close              |             643 |                 33% |                     79% |               Rs -0.029 a unit |                           -1.1 |
| one option's 15:15 close              |             643 |                 45% |                     88% |               Rs +0.001 a unit |                           +0.1 |
| one option's 15:29 close              |             643 |                 45% |                     80% |               Rs +0.030 a unit |                           +1.3 |
| the straddle's change, 15:00 to 15:15 |             321 |                   - |                       - |                  Rs +4.6 a lot |                           +1.4 |
| the straddle's change, 15:00 to 15:29 |             321 |                   - |                       - |                  Rs +9.0 a lot |                           +2.1 |

What this table says: the two recordings often differ by a tick or more at a given minute, but the gaps cancel: Dhan measures the straddle's
fall to 15:29 about Rs 9 a lot smaller than the workbook, so if anything the grade understates the dip.

Worth noticing: the day-to-day disagreement, about Rs 79 a lot, is small beside the Rs 700-odd spread of daily results, so it adds a little
noise and no result.

## The discovery tie-out: does this file reproduce the peek?

One row is one number the discovery peek (60_peek_close_dip.py) printed on the Kaggle chains, 2020-01 to 2024-10, against the same number
recomputed here with the peek's own strike rule, imported unchanged; shown are the day counts, the break-even spreads and the minute path.

- figure: which cell and which number; ordinary days are days that are not a weekly expiry day
- the peek (NOTES.md): the number as NOTES.md and the brief quote it, rounded as printed
- this file: the same number from this file's code on the same chains
- same: yes if the two agree to the printed rounding

| figure                                                    |   the peek (NOTES.md) |   this file |   same |
|:----------------------------------------------------------|----------------------:|------------:|-------:|
| 15:00 to 15:29, ordinary days: days                       |                   943 |         943 |    yes |
| 15:00 to 15:29, ordinary days: break-even half-spread, Rs |                  0.69 |        0.69 |    yes |
| 15:00 to 15:15, ordinary days: break-even half-spread, Rs |                   0.1 |         0.1 |    yes |
| 15:00 to 15:29, expiry days: days                         |                   252 |         252 |    yes |
| path, ordinary days: median change by 15:05, Rs a lot     |                   -71 |         -71 |    yes |
| path, ordinary days: median change by 15:15, Rs a lot     |                   -86 |         -86 |    yes |
| path, ordinary days: median change by 15:20, Rs a lot     |                   -75 |         -75 |    yes |
| path, ordinary days: median change by 15:25, Rs a lot     |                  -169 |        -169 |    yes |
| path, ordinary days: median change by 15:27, Rs a lot     |                  -131 |        -131 |    yes |
| path, ordinary days: median change by 15:28, Rs a lot     |                  -176 |        -176 |    yes |
| path, ordinary days: median change by 15:29, Rs a lot     |                  -240 |        -240 |    yes |

What this table says: all 23 numbers the peek printed are reproduced exactly, its profit figures included, so the code that grades the Dhan
months is the code that found the effect.

## The power limit, computed before any graded profit

Before any graded result was computed, the script counted the graded days that have prices for each cell and asked how big an average those
few days could show. The spread of daily results comes from the discovery years.

One row is one graded cell, after charges and the measured half-spread (half the gap between the best buying and selling quotes, paid on
every order, as row 62 measured it).

- graded cell: which trade, on which kind of day
- bar, luck-wobbles: the luck-wobble (t-stat) the gate asks for
- graded days with prices: graded days on which both legs traded at entry and exit (row 61: days with the signal and a traded call at 15:01)
- discovery spread of daily results, Rs: the standard deviation (how far one day's result typically lands from the average) in the discovery years, rupees a lot
- smallest average that clears the bar, Rs a day: the bar times the spread divided by the square root of the days
- discovery average, Rs a day: what the same cell made in the discovery years, in-sample
- luck-wobbles the discovery average would give here: the t-stat a repeat of the discovery average would score on the graded days

| graded cell                                 |   bar, luck-wobbles |   graded days with prices |   discovery spread of daily results, Rs |   smallest average that clears the bar, Rs a day |   discovery average, Rs a day |   luck-wobbles the discovery average would give here |
|:--------------------------------------------|--------------------:|--------------------------:|----------------------------------------:|-------------------------------------------------:|------------------------------:|-----------------------------------------------------:|
| row 60, 15:00 to 15:15, ordinary days       |                 2.5 |                       114 |                                     512 |                                             +120 |                            +1 |                                                +0.03 |
| row 60, 15:00 to 15:29, ordinary days       |                 2.5 |                       114 |                                     737 |                                             +173 |                          +179 |                                                +2.59 |
| row 60, 15:00 to 15:15, expiry days         |                 2.5 |                        29 |                                   1,200 |                                             +557 |                          +254 |                                                +1.14 |
| row 60, 15:00 to 15:29, expiry days         |                 2.5 |                        29 |                                   1,262 |                                             +586 |                          +366 |                                                +1.56 |
| row 61, the call sold at 15:01 after a fall |                 2.0 |                        58 |                                     688 |                                             +181 |                           +49 |                                                +0.54 |

What this table says: only row 60, 15:00 to 15:29, ordinary days would clear its bar at the discovery-sized effect: on ordinary days 15:00
to 15:29 needs Rs +173 a day, against the discovery's Rs +179.

This is a known limit, stated before the result: 114 ordinary days leave little room. A repeat of the discovery-sized dip would score about
2.6 luck-wobbles against a bar of 2.5, so even a real dip of that size could miss the bar on these days.

## The days and prices used

One row is one sample of days, counted for the graded 15:00-to-15:29 sale.

- sample: which days, and whether a test had read them
- trading days: days with option bars and an index price
- index source: where the index level came from: the NSE index minute file or Dhan's own spot_price
- 15:00 straddle sales: ordinary days: days traded that are not a weekly expiry
- 15:00 straddle sales: expiry days: days on which the contract expired
- days dropped: no strike with both legs traded: days with no strike within 100 points whose call and put both traded at 15:00 and 15:29
- strike was the nearest listed: share of trades whose strike was the one nearest the index

| sample                                                   |   trading days |                       index source |   15:00 straddle sales: ordinary days |   15:00 straddle sales: expiry days |   days dropped: no strike with both legs traded |   strike was the nearest listed |
|:---------------------------------------------------------|---------------:|-----------------------------------:|--------------------------------------:|------------------------------------:|------------------------------------------------:|--------------------------------:|
| discovery, Kaggle 2020-01 to 2024-10 (in-sample)         |           1196 |                 index file on 1196 |                                   943 |                                 252 |                                               1 |                           99.7% |
| partly seen, Dhan 2025-07-03 to 2026-06-30               |            243 | index file on 212, Dhan spot on 31 |                                   190 |                                  51 |                                               2 |                           99.2% |
| graded, Dhan 2025-01-01 to 07-02 and 2026-07-01 to 07-24 |            143 | index file on 125, Dhan spot on 18 |                                   114 |                                  29 |                                               0 |                           97.9% |

What this table says: almost every day is traded at the strike nearest the index; drops are too few to move any figure.

## The grade: the months no test had read

One row is one trade on the graded days, one lot of 75 units, after the discount broker's charges and the measured half-spread, paid on every leg each
way at the half-spread row 62 measured for that minute and kind of day.

- trade: which sale, entry and exit times, and which days; only the rows marked PASS or fail are graded
- days: graded days traded
- measured half-spread paid, Rs a unit: the average half-spread its legs paid, rupees a unit a side: Rs 0.10 on an ordinary day, Rs 0.075 the day before expiry, Rs 0.025 after 14:00 on expiry day
- Rs a day after cost: average profit a day after charges and that spread, rupees a lot of 75
- luck-wobbles: its t-stat; the gate needs above 2.5 (row 60) or above 2 (row 61)
- break-even half-spread, Rs: the one even half-spread, paid on every leg in and out, at which the average profit is zero, rupees a unit; the break-even spread
- gate: PASS or fail on the registered gate; sensitivity, reference and control rows are not graded

| trade                                                      |   days |   measured half-spread paid, Rs a unit |   Rs a day after cost |   luck-wobbles |   break-even half-spread, Rs |       gate |
|:-----------------------------------------------------------|-------:|---------------------------------------:|----------------------:|---------------:|-----------------------------:|-----------:|
| row 60: straddle 15:00 to 15:15, ordinary days             |    114 |                                  0.093 |                  -110 |          -2.53 |   none: loses with no spread |       fail |
| row 60: straddle 15:00 to 15:29, ordinary days             |    114 |                                  0.093 |                  +209 |          +3.34 |                         0.79 |       PASS |
| row 60: straddle 15:00 to 15:15, expiry days               |     29 |                                  0.025 |                  +171 |          +1.05 |                         0.60 |       fail |
| row 60: straddle 15:00 to 15:29, expiry days               |     29 |                                  0.025 |                  +186 |          +0.82 |                         0.65 |       fail |
| row 60 sensitivity: straddle 15:01 to 15:15, ordinary days |    114 |                                  0.093 |                  -156 |          -3.45 |   none: loses with no spread | not graded |
| row 60 sensitivity: straddle 15:01 to 15:29, ordinary days |    114 |                                  0.093 |                  +169 |          +2.64 |                         0.66 | not graded |
| row 60 sensitivity: straddle 15:01 to 15:15, expiry days   |     29 |                                  0.025 |                  +306 |          +2.58 |                         1.05 | not graded |
| row 60 sensitivity: straddle 15:01 to 15:29, expiry days   |     29 |                                  0.025 |                  +144 |          +0.77 |                         0.51 | not graded |
| row 61: call sold at 15:01 after a fall                    |     58 |                                  0.079 |                   -37 |          -0.36 |   none: loses with no spread |       fail |
| row 61 reference: call sold at 15:00 after a fall          |     58 |                                  0.079 |                   +54 |          +0.52 |                         0.44 | not graded |
| row 61 control: put sold at 15:01 after a rise             |     85 |                                  0.080 |                    -7 |          -0.10 |                         0.03 | not graded |

What this table says: 15:00 to 15:29, ordinary days clears the gate: Rs +209 a day after cost (t +3.34), breaking even at a half-spread of
Rs 0.79 against the Rs 0.09 it paid; the sold call lost Rs 37 a trade (t -0.36).

Worth noticing: the 15:15 buy-back lost Rs 110 a day on ordinary days (t -2.53) while the 15:29 one made money: the dip arrived in the last
14 minutes.

## Beside the grade: the same trades on the partly-seen months and the discovery years

One row is one trade, after charges and the measured spread; the three groups of columns are the three samples.

- trade: which sale and which days; the 10:30 and 13:00 rows are the time-of-day control, not graded
- discovery: days: days traded, Kaggle chains 2020-01 to 2024-10, where the dip was found (in-sample)
- discovery: Rs a day: average profit a day after charges and the measured spread, rupees a lot of 75
- discovery: luck-wobbles: its t-stat
- partly seen: days: days traded, Dhan 2025-07-03 to 2026-06-30, partly seen by row 51
- partly seen: Rs a day: average profit a day after charges and the measured spread, rupees a lot of 75
- partly seen: luck-wobbles: its t-stat
- graded: days: days traded, Dhan's graded months
- graded: Rs a day: average profit a day after charges and the measured spread, rupees a lot of 75
- graded: luck-wobbles: its t-stat

| trade                                                        |   discovery: days |   discovery: Rs a day |   discovery: luck-wobbles |   partly seen: days |   partly seen: Rs a day |   partly seen: luck-wobbles |   graded: days |   graded: Rs a day |   graded: luck-wobbles |
|:-------------------------------------------------------------|------------------:|----------------------:|--------------------------:|--------------------:|------------------------:|----------------------------:|---------------:|-------------------:|-----------------------:|
| straddle 15:00 to 15:15, ordinary days                       |               943 |                    +1 |                     +0.09 |                 190 |                     -64 |                       -1.80 |            114 |               -110 |                  -2.53 |
| straddle 15:00 to 15:15, expiry days                         |               252 |                  +254 |                     +3.36 |                  53 |                     +47 |                       +0.32 |             29 |               +171 |                  +1.05 |
| straddle 15:00 to 15:29, ordinary days                       |               943 |                  +179 |                     +7.45 |                 190 |                    +208 |                       +3.20 |            114 |               +209 |                  +3.34 |
| straddle 15:00 to 15:29, expiry days                         |               252 |                  +366 |                     +4.60 |                  51 |                    +112 |                       +0.66 |             29 |               +186 |                  +0.82 |
| straddle 15:01 to 15:15, ordinary days (sensitivity)         |               943 |                    -9 |                     -0.55 |                 190 |                     -89 |                       -2.66 |            114 |               -156 |                  -3.45 |
| straddle 15:01 to 15:15, expiry days (sensitivity)           |               252 |                  +189 |                     +2.81 |                  53 |                    +100 |                       +0.66 |             29 |               +306 |                  +2.58 |
| straddle 15:01 to 15:29, ordinary days (sensitivity)         |               943 |                  +167 |                     +6.87 |                 190 |                    +195 |                       +3.26 |            114 |               +169 |                  +2.64 |
| straddle 15:01 to 15:29, expiry days (sensitivity)           |               252 |                  +275 |                     +3.89 |                  51 |                    +128 |                       +0.80 |             29 |               +144 |                  +0.77 |
| straddle 10:30 to 10:45, ordinary days (time-of-day control) |               942 |                   -83 |                     -5.30 |                 190 |                     -73 |                       -2.63 |            114 |               -103 |                  -1.55 |
| straddle 10:30 to 10:45, expiry days (time-of-day control)   |               253 |                    +9 |                     +0.32 |                  53 |                    +152 |                       +2.89 |             29 |                -20 |                  -0.09 |
| straddle 10:30 to 10:59, ordinary days (time-of-day control) |               942 |                   -39 |                     -1.52 |                 190 |                      +1 |                       +0.03 |            114 |               -163 |                  -1.64 |
| straddle 10:30 to 10:59, expiry days (time-of-day control)   |               253 |                   +49 |                     +1.01 |                  53 |                    +254 |                       +2.28 |             29 |               +138 |                  +0.44 |
| straddle 13:00 to 13:15, ordinary days (time-of-day control) |               943 |                   -55 |                     -3.82 |                 190 |                     -49 |                       -1.90 |            114 |                -12 |                  -0.26 |
| straddle 13:00 to 13:15, expiry days (time-of-day control)   |               253 |                    +4 |                     +0.11 |                  53 |                     +14 |                       +0.22 |             29 |                +19 |                  +0.08 |
| straddle 13:00 to 13:29, ordinary days (time-of-day control) |               943 |                    -4 |                     -0.24 |                 190 |                     +10 |                       +0.31 |            114 |               +124 |                  +1.42 |
| straddle 13:00 to 13:29, expiry days (time-of-day control)   |               253 |                   +28 |                     +0.38 |                  53 |                     +94 |                       +0.91 |             29 |               +111 |                  +0.38 |
| row 61: call sold at 15:01 after a fall                      |               554 |                   +49 |                     +1.66 |                 126 |                     +66 |                       +0.75 |             58 |                -37 |                  -0.36 |
| row 61 reference: call sold at 15:00                         |               554 |                  +138 |                     +4.67 |                 126 |                     +84 |                       +1.03 |             58 |                +54 |                  +0.52 |
| row 61 control: put sold at 15:01 after a rise               |               642 |                   +67 |                     +2.38 |                 117 |                      -5 |                       -0.07 |             85 |                 -7 |                  -0.10 |

What this table says: the 15:00-to-15:29 sale on ordinary days made Rs +179 in the discovery years (t +7.45), Rs +208 on the partly-seen
months (t +3.20) and Rs +209 on the graded months (t +3.34).

Worth noticing: the 15-minute sale makes nothing at any hour, at most Rs +1 a day: at 10:30 (Rs -83, Rs -73, Rs -103), at 13:00 (Rs -55, Rs
-49, Rs -12) and at 15:00 (Rs +1, Rs -64, Rs -110), discovery, partly seen and graded in turn. On ordinary days only the 15:00 sale held to
15:29 makes money in all three samples, so the fall belongs to the last quarter-hour, not to 15:00.

## Row 61: how the sold call's trades ended

One row is one sample; each trade is the call sold at 15:01 after the 15:00 close came in at or below the 14:45 close, after charges and the
measured spread.

- sample: which days
- trades: signal days traded
- index reached the target first, of trades that reached a level: share of trades reaching a level whose first level was the fall (good for the seller)
- ended at the target: trades bought back when the index fell 0.12%
- Rs a trade at the target: their average profit after cost, rupees a lot
- ended at the stop: trades bought back when the index rose 0.12%
- Rs a trade at the stop: their average profit after cost
- ended at 15:15: trades reaching neither level, bought back at the 15:15 close
- Rs a trade at 15:15: their average profit after cost

| sample      |   trades |   index reached the target first, of trades that reached a level |   ended at the target |   Rs a trade at the target |   ended at the stop |   Rs a trade at the stop |   ended at 15:15 |   Rs a trade at 15:15 |
|:------------|---------:|-----------------------------------------------------------------:|----------------------:|---------------------------:|--------------------:|-------------------------:|-----------------:|----------------------:|
| discovery   |      554 |                                                            57.2% |                   183 |                       +708 |                 137 |                     -757 |              234 |                    +5 |
| partly seen |      126 |                                                            64.9% |                    37 |                     +1,170 |                  20 |                   -1,163 |               69 |                  -169 |
| graded      |       58 |                                                            52.6% |                    10 |                       +842 |                   9 |                   -1,119 |               39 |                   -12 |

What this table says: on the graded months row 51's lean was weak, 52.6% of trades reaching a level hit the fall first, and 39 of 58 trades
reached neither level and were bought back at 15:15 (Rs -12 a trade); a right call kept Rs +842 and a wrong one cost Rs -1,119.

## The minute path of the 15:00 straddle (descriptive, not graded)

One row is one minute after 15:00 (or one step between two minutes); each column is one sample and kind of day.

- minute: the minute whose close is compared with the 15:00 close; the step rows compare two marks
- discovery, ordinary: median (the middle day's value) change in the straddle's market value from 15:00, rupees a lot of 75, ordinary days, discovery sample; a price path, not a trade, so no cost
- discovery, expiry: median (the middle day's value) change in the straddle's market value from 15:00, rupees a lot of 75, expiry days, discovery sample; a price path, not a trade, so no cost
- partly seen, ordinary: median (the middle day's value) change in the straddle's market value from 15:00, rupees a lot of 75, ordinary days, partly seen sample; a price path, not a trade, so no cost
- partly seen, expiry: median (the middle day's value) change in the straddle's market value from 15:00, rupees a lot of 75, expiry days, partly seen sample; a price path, not a trade, so no cost
- graded, ordinary: median (the middle day's value) change in the straddle's market value from 15:00, rupees a lot of 75, ordinary days, graded sample; a price path, not a trade, so no cost
- graded, expiry: median (the middle day's value) change in the straddle's market value from 15:00, rupees a lot of 75, expiry days, graded sample; a price path, not a trade, so no cost

| minute                                |   discovery, ordinary |   discovery, expiry |   partly seen, ordinary |   partly seen, expiry |   graded, ordinary |   graded, expiry |
|:--------------------------------------|----------------------:|--------------------:|------------------------:|----------------------:|-------------------:|-----------------:|
| 15:05                                 |                   -71 |                -300 |                     -23 |                  -150 |               -101 |             -143 |
| 15:10                                 |                   -82 |                -422 |                     +39 |                  -112 |                -32 |             -206 |
| 15:15                                 |                   -86 |                -428 |                     -41 |                  -191 |                +86 |             -334 |
| 15:20                                 |                   -75 |                -441 |                     -81 |                  -304 |                 +8 |             -345 |
| 15:25                                 |                  -169 |                -518 |                    -120 |                  -221 |                -47 |             -322 |
| 15:27                                 |                  -131 |                -504 |                    -159 |                  -345 |               -142 |             -338 |
| 15:28                                 |                  -176 |                -508 |                    -171 |                  -304 |               -173 |             -375 |
| 15:29                                 |                  -240 |                -518 |                    -257 |                  -322 |               -326 |             -371 |
| step 15:20 to 15:25                   |                  -112 |                 -43 |                     -73 |                   -30 |                -32 |              +38 |
| step 15:28 to 15:29 (the last minute) |                   -64 |                  -4 |                     -75 |                    -8 |               -101 |               -4 |
| days                                  |                   943 |                 252 |                     190 |                    51 |                114 |               29 |

What this table says: the last-minute drop recurs on ordinary days, larger than before (a median Rs -101 a lot graded and Rs -75 partly
seen, against Rs -64 in 2020-24); the drop at 15:25 does not recur as a dip: the 15:20-to-15:25 step is Rs -32 against Rs -112, and from
15:20 the straddle slides steadily to 15:29 instead of dipping and recovering.

Worth noticing: by 15:29 the graded straddle stood a median Rs -326 from its 15:00 value, against Rs -240 in 2020-24, yet at 15:15 it stood
Rs +86: the first quarter-hour after 15:00 gave nothing. On expiry days no sample shows a last-minute drop.

## What this is worth on the test capital

One row is one trade at one position size on the test capital, in lots of 65 units, the lot in force today. Risk-managed is the most lots whose
worst losing run stays at or under 20% of capital; all-in is the most the margin allows.

- trade and size: which trade, at which of the two sizes
- lots of 65: how many lots
- margin needed, Rs: the exchange margin blocked for that many lots
- profit per month, Rs: the graded months' total profit after cost, divided by their 6.8 months
- worst losing run on the whole record, Rs: the drawdown: the largest fall from a high point of the running total to a later low, over 2020-01 to 2026-07 with all three samples in date order
- worst losing run, % of capital: the same as a share of the test capital
- worst losing run on the graded months alone, Rs: the same drawdown measured on the graded months only

| trade and size                                               |   lots of 65 |   margin needed, Rs |   profit per month, Rs |   worst losing run on the whole record, Rs |   worst losing run, % of capital |   worst losing run on the graded months alone, Rs |
|:-------------------------------------------------------------|-------------:|--------------------:|-----------------------:|-------------------------------------------:|---------------------------------:|--------------------------------------------------:|
| row 60: straddle 15:00 to 15:29, ordinary days, risk-managed |            5 |             988,060 |                +15,193 |                                    -28,680 |                                3 |                                           -22,079 |
| row 60: straddle 15:00 to 15:29, ordinary days, all-in       |            5 |             988,060 |                +15,193 |                                    -28,680 |                                3 |                                           -22,079 |
| row 61: call sold at 15:01 after a fall, risk-managed        |            5 |             834,675 |                 -1,358 |                                    -57,687 |                                6 |                                           -15,764 |
| row 61: call sold at 15:01 after a fall, all-in              |            5 |             834,675 |                 -1,358 |                                    -57,687 |                                6 |                                           -15,764 |

What this table says: at 5 lots the 15:00-to-15:29 ordinary-day sale makes about Rs 15,193 a month on the graded months, and its worst run
on record would have cost Rs 28,680.

Worth noticing: the margin binds first: 5 lots block Rs 988,060 of the test capital, and their worst run, 3% of capital, is inside the 20%
limit, so the two sizes are the same number of lots.

The margin is the exchange's SPAN-plus-exposure figure (the deposit its risk formula requires) for 18 September 2026 (Source: Web -
https://www.marketcalls.in/python/python-tutorial-on-span-margin-calculator-using-marginism.html, via row 50's report; validate before
quoting). A broker can block more, and on expiry day an extra 2% of contract value per short leg applies, so all-in on an expiry day is
lower than shown.

## Verdict

Row 60, 15:00 to 15:15, ordinary days: the gate asked whether the sale made money after cost by more than 2.5 luck-wobbles. It made Rs -110
a day over 114 days, -2.53 luck-wobbles, so it fails.

Row 60, 15:00 to 15:29, ordinary days: the gate asked whether the sale made money after cost by more than 2.5 luck-wobbles. It made Rs +209
a day over 114 days, +3.34 luck-wobbles, so it passes.

Row 60, 15:00 to 15:15, expiry days: the gate asked whether the sale made money after cost by more than 2.5 luck-wobbles. It made Rs +171 a
day over 29 days, +1.05 luck-wobbles, so it fails.

Row 60, 15:00 to 15:29, expiry days: the gate asked whether the sale made money after cost by more than 2.5 luck-wobbles. It made Rs +186 a
day over 29 days, +0.82 luck-wobbles, so it fails.

Row 61: the gate asked whether the call sold at 15:01 on the 15:00 selling signal made money after cost by more than 2 luck-wobbles. It made
Rs -37 a trade over 58 trades, -0.36 luck-wobbles, so it fails.

Graded at the measured spread (row 62); the registration's Rs 0.50 was a placeholder for a cost that had not been measured.

What no table here prices: the last minute at the quotes. Row 62's snapshots end about 15:28; up to there the 15:00-to-close sale on
ordinary days, sold at the bids and bought back at the asks, kept Rs +83 a lot a day (t 1.04, 63 days). The minute bars fall about another
Rs 100 in the last minute, so the pass leans on it. The owner's live 15:29 bid-ask log (results/close_spread_log.csv) or a one-lot live
trial settles it.

## The three things to take away

1. The closing dip came back on months no test had read: the 15:00 straddle sold and bought back at 15:29 on ordinary days made Rs +209 a
day after cost (t +3.34), against Rs +179 where it was found and Rs +208 on the partly-seen months. Against the registered bar of 2.5, row
60 passes.

2. It is not settled until the last minute is measured at the quotes. On real bids and asks to about 15:28 the sale kept Rs +83 a lot a day
(t 1.04, 63 days), and much of the fall comes in the final minute, which no quote data covers. results/close_spread_log.csv or a one-lot
live trial settles it.

3. The money is all after 15:15: bought back at 15:15 the same sale lost Rs 110 a day (t -2.53), as the 15-minute sale at 10:30 or 13:00
does. The sold call on the 15:00 signal lost Rs 37 a trade (t -0.36): row 61 fails.
