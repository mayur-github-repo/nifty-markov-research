Is T1 safe at the 4 lots the tracker carried? NO. The risk-managed size is 3 lots on the test capital: in the backtest that earned about Rs 12,391
a month (Rs 953.1 a week a lot), and the worst case it is sized for, the largest move of 2008-2026 at today's market, costs Rs 197,837
(19.8% of capital).

# Row 96 - how many lots of T1 survive a week like 2 Nov 2026?

Terms are explained in plain words in GLOSSARY.md. New here: an EXCURSION is how far NIFTY's close got from the week's entry close, counted
in the sigmas T1 places its strikes with (India VIX scaled to the days left to expiry). T1 sells its put and call 1.5 sigmas away, so an
excursion past 1.5 means a sold strike was reached at a daily close. Every rupee figure is per lot of 65 after the discount broker's charges and row
77's half-spread, through row 77's own cost function.

What was measured. The forward ledger's week of 2 Nov 2026 lost Rs 50,420.73 a lot, more than twice row 77's worst backtest week. This row
asks how many lots fit on the test capital if the plan must survive weeks like it. It looks two ways: (A) the worst losing run on everything T1
has been priced on with real prices, the backtest and the forward weeks; (B, C) how far NIFTY has run past T1's strikes in any week since
India VIX began in March 2008, and what the largest such week would cost the position the ledger holds now. It changes nothing in row 77's
rule, only the size, and it is not new evidence that the trade works.

## The rule, registered before the run

```
 (as registered in research/roadmap.md row 96 on 2026-11-14, before any week of 2008-2026 was measured for it;
the two amendments marked below were made the same day, before any figure was computed)
    (A) THE REAL-PRICE RECORD. Row 77's 385 weeks marked at every daily close, followed in date order by the forward
        ledger's settled weeks (data/strangle77_ledger.csv EXIT lines: each week's worst mark, then its profit after cost).
        Measured: worst week and worst losing run on daily marks. AMENDED: results/79_daily_book.csv holds only the three
        components' common window (2020-01-01 to 2026-05-19), so the 385 weeks are marked through 79_short_vol_book.py's
        comp_b(), as rows 87 and 94 did, and tied out first to row 77's weeks to the paisa and to row 79's worst run on daily
        marks 44,865, worst week -23,981 and worst mid-week mark -34,064.
    (B) THE STRESS RECORD. Every calendar week from 2008-03-03 to the week of 2 Nov 2026 on NSE's official NIFTY close and
        India VIX: entry = the close of the week's first trading day, S0; the contract T1 would sell = the first weekly expiry
        after the week's Friday on the calendar of rows 76 and 81 (Thursday to Aug 2025, Tuesday from Sep 2025, stepped back
        over holidays; before Feb 2019 the Thursday calendar as if weeklies had existed); sigma = entry-day India VIX / 100 x
        sqrt(calendar days to that expiry / 365), the sigma T1 places its strikes with; at each later close of the week
        m = ln(close / S0) / sigma, and the week's EXCURSION = the largest |m|, with its sign and weekday. A week without an
        entry-day India VIX, or without a close after entry, is dropped and counted. Measured: the maximum and the 99th
        percentile; by year, the weeks, how many passed 1.5 (a sold strike reached at a close) and 3.0, and the largest;
        2008-2018 against 2019-2026; the ten largest weeks.
    (C) STRESS LOSS PER LOT at the reference market, the week of 9 Nov 2026's position as the ledger sold it: NIFTY moved to
        S0 x exp(m* x sigma) and to S0 x exp(-m* x sigma) on the weekday the excursion happened (S3: Friday), with time left
        to expiry under the Tuesday calendar (Tuesday 7, Wednesday 6, Thursday 5, Friday 4 calendar days; AMENDED: a weekend
        special session counts its own days, Saturday 3, Sunday 2); each leg valued by row 77's bs_price at India VIX x 1.25
        (row 77's fallback, floored at intrinsic value) and both bought back at those values after row 77's cost(); the
        worse direction is the stress loss. Levels m*: S1 = the week of 2 Nov 2026's own excursion; S2 = the largest
        excursion of 2008-2026; S3 = its 99th percentile. Reported beside them, not part of the decision: the same levels at
        India VIX 12, 15, 20 and 25 with the reference NIFTY close, an 8-day expiry, strikes at 1.5 sigma on the 50-point
        grid and entry prices by row 77's bs_price at that India VIX.
    (D) LOTS. For each loss, the most whole lots whose loss stays within 20% of the test capital (Rs 2,00,000); all-in = the most
        lots the margin allows at 11% of notional at the reference NIFTY close (an assumption, not SPAN).
    DECISION RULE: the tracker's risk-managed size for T1 = the most whole lots such that both (i) the worst losing run of
        (A) and (ii) the S2 stress loss of (C) stay within 20% of the test capital, at least 1 and at most all-in; if even 1 lot
        breaks (ii), the tracker shows 1 lot with that warning. At that size: the backtest's profit a month, labelled as such.
```

## Checks before anything new

One row is one published figure that the rebuilt record must reproduce before anything new is computed.

| check                                                                | published                      | rebuilt                                               | same   |
|:---------------------------------------------------------------------|:-------------------------------|:------------------------------------------------------|:-------|
| row 77's 385 weeks rebuilt through comp_b(), every week to the paisa | 385 weeks, Rs +953 a lot of 65 | 385 weeks, Rs +953; largest gap on any week Rs 0.0000 | yes    |
| row 79's worst losing run on daily marks                             | 44,865                         | 44,865                                                | yes    |
| row 77's worst week                                                  | -23,981                        | -23,981                                               | yes    |
| row 79's worst mid-week mark                                         | -34,064                        | -34,064                                               | yes    |

What this table says: the rebuilt backtest is the same, week by week, as the one rows 77, 79 and 94 published.

## (A) The real-price record: the backtest and the forward weeks

One row is one stretch of real-price record, per lot of 65. The forward weeks are the ledger's settled weeks; the ledger keeps only two
marks a week, the worst daily close and the exit, so the forward part of the run rests on those two points.

| record                                            |   Rs a week |   worst week, Rs |   worst losing run on daily marks, Rs |   most lots within 20% |
|:--------------------------------------------------|------------:|-----------------:|--------------------------------------:|-----------------------:|
| row 77 backtest, 385 weeks (Feb 2019 to Sep 2026) |        +953 |          -23,981 |                               -44,865 |                      4 |
| forward ledger, 3 weeks (from 2026-10-19)         |     -16,076 |          -50,421 |                               -50,421 |                      3 |
| both, joined in date order (decision part (i))    |             |          -50,421 |                               -50,421 |                      3 |

What this table says: the forward week of 2 Nov alone lost more than the backtest's worst losing run, so the most lots that keep the worst
run on record within 20% of the test capital falls from 4 to 3.

| week of    | strikes (put / call)   |   worst mark, Rs |   profit after cost, Rs | written late?   |
|:-----------|:-----------------------|-----------------:|------------------------:|:----------------|
| 2026-10-19 | 22150 / 23650          |             -319 |                    -215 | yes             |
| 2026-10-26 | 21900 / 23650          |           +1,466 |                  +2,409 | yes             |
| 2026-11-02 | 22700 / 24200          |          -22,556 |                 -50,421 | no              |

What this table says: these are the ledger's own lines; the weeks of 19 and 26 Oct were written late, the week of 2 Nov on time by the
ledger's rule.

Worth noticing: the backtest's last week starts 2026-09-21 and the ledger's first 2026-10-19, so the weeks of 28 Sep, 5 Oct and 12 Oct are
in neither record; the joined run crosses that three-week gap.

## (B) How far NIFTY has run past T1's strikes, every week since March 2008

Weeks measured: 968, from 2008-03-03 to 2026-11-02; dropped 7 (no India VIX on the entry day: 7, no close after entry: 0). One row is one
stretch of years.

| years                                                  |   weeks | weeks a sold strike was reached at a close (past 1.5)   |   weeks past 3.0 |   1-in-100-weeks move, sigmas |   largest move, sigmas | largest, week of   |
|:-------------------------------------------------------|--------:|:--------------------------------------------------------|-----------------:|------------------------------:|-----------------------:|:-------------------|
| 2008-2018 (before weekly options)                      |     565 | 16 (2.8%)                                               |                0 |                         1.880 |                  2.330 | 2018-10-01 (down)  |
| 2019-2026 (the backtest's years and the forward weeks) |     403 | 9 (2.2%)                                                |                1 |                         1.690 |                  3.060 | 2026-11-02 (up)    |
| all weeks                                              |     968 | 25 (2.6%)                                               |                1 |                         1.850 |                  3.060 | 2026-11-02 (up)    |

What this table says: the largest move of 2008-2026 at a daily close is 3.06 sigmas, in the week of 2026-11-02 (up, +6.78% by Friday's
close); the week of 2 Nov 2026 went 3.06; a move of 1.85 or more came about once in 100 weeks.

One row is one year: its weeks, how many reached a sold strike at a close, how many went past 3 sigmas, and the largest move.

|   year |   weeks |   past 1.5 |   past 3.0 |   largest, sigmas | largest, week of           |
|-------:|--------:|-----------:|-----------:|------------------:|:---------------------------|
|   2008 |      43 |          3 |          0 |             2.110 | 2008-10-20 (down, -17.25%) |
|   2009 |      52 |          1 |          0 |             1.590 | 2009-07-13 (up, +10.09%)   |
|   2010 |      52 |          0 |          0 |             1.330 | 2010-11-22 (down, -4.29%)  |
|   2011 |      52 |          1 |          0 |             1.830 | 2011-08-01 (down, -5.54%)  |
|   2012 |      53 |          2 |          0 |             1.750 | 2012-11-26 (up, +4.33%)    |
|   2013 |      52 |          1 |          0 |             1.880 | 2013-03-04 (up, +4.34%)    |
|   2014 |      52 |          3 |          0 |             1.910 | 2014-10-27 (up, +4.14%)    |
|   2015 |      52 |          0 |          0 |             1.430 | 2015-01-05 (down, -3.30%)  |
|   2016 |      52 |          3 |          0 |             2.060 | 2016-02-29 (up, +7.13%)    |
|   2017 |      52 |          1 |          0 |             1.780 | 2017-08-07 (down, -3.45%)  |
|   2018 |      53 |          1 |          0 |             2.330 | 2018-10-01 (down, -6.28%)  |
|   2019 |      52 |          0 |          0 |             1.110 | 2019-09-16 (down, -2.71%)  |
|   2020 |      52 |          2 |          0 |             1.940 | 2020-02-24 (down, -5.31%)  |
|   2021 |      49 |          0 |          0 |             1.200 | 2021-08-02 (up, +2.58%)    |
|   2022 |      51 |          2 |          0 |             1.510 | 2022-02-21 (down, -5.57%)  |
|   2023 |      52 |          0 |          0 |             1.390 | 2023-06-26 (up, +2.66%)    |
|   2024 |      51 |          2 |          0 |             1.930 | 2024-12-16 (down, -4.38%)  |
|   2025 |      52 |          1 |          0 |             1.650 | 2025-03-17 (up, +3.74%)    |
|   2026 |      44 |          2 |          1 |             3.060 | 2026-11-02 (up, +6.78%)    |

What this table says: weeks that reach a sold strike come every year; weeks past 3 sigmas are rare, and the years they fell in are listed
above.

One row is one of the ten largest weeks: entry close, India VIX that day, the day of the largest move and its size.

| week of    |   India VIX at entry |   days to expiry | day of the largest move   | move from entry   |   sigmas |
|:-----------|---------------------:|-----------------:|:--------------------------|:------------------|---------:|
| 2026-11-02 |               15.500 |                7 | 2026-11-06 (Friday)       | +6.78%            |    3.060 |
| 2018-10-01 |               16.840 |               10 | 2018-10-05 (Friday)       | -6.28%            |    2.330 |
| 2008-10-20 |               57.130 |                9 | 2008-10-24 (Friday)       | -17.25%           |    2.110 |
| 2016-02-29 |               20.160 |               10 | 2016-03-04 (Friday)       | +7.13%            |    2.060 |
| 2016-05-23 |               16.160 |               10 | 2016-05-27 (Friday)       | +5.51%            |    2.000 |
| 2020-02-24 |               17.000 |               10 | 2020-02-28 (Friday)       | -5.31%            |    1.940 |
| 2024-12-16 |               14.020 |               10 | 2024-12-20 (Friday)       | -4.38%            |    1.930 |
| 2014-10-27 |               13.520 |                9 | 2014-10-31 (Friday)       | +4.14%            |    1.910 |
| 2014-03-03 |               15.280 |               10 | 2014-03-07 (Friday)       | +4.91%            |    1.890 |
| 2013-03-04 |               13.670 |               10 | 2013-03-08 (Friday)       | +4.34%            |    1.880 |

What this table says: the largest weeks are the ones T1 is sized against; a big move in percent is not always a big move in sigmas, because
India VIX was already high in some of those weeks.

## (C) What those moves would cost the position the ledger holds now

The reference position is the ledger's week of 9 Nov 2026: NIFTY 25,044.65, India VIX 17.42, sigma 2.58%, the 24,100 put sold at 24.70 and
the 26,050 call at 20.65, expiring 2026-11-17, credit Rs 2,947.75 a lot. Each level moves NIFTY up and down by that many sigmas on the
weekday it happened; both legs are valued at India VIX x 1.25 and bought back after cost. One row is one level, in the direction that costs
more.

| level                                         |   sigmas | on                   | NIFTY moved to   |   put bought back at |   call bought back at |   loss after cost, Rs a lot |   most lots within 20% |
|:----------------------------------------------|---------:|:---------------------|:-----------------|---------------------:|----------------------:|----------------------------:|-----------------------:|
| S1: the week of 2 Nov 2026's own move         |    3.060 | Friday (4 days left) | 27,099 (up)      |                0.050 |              1059.080 |                      65,946 |                      3 |
| S2: the largest move of 2008-2026             |    3.060 | Friday (4 days left) | 27,099 (up)      |                0.050 |              1059.080 |                      65,946 |                      3 |
| S3: the 1-in-100-weeks move (99th percentile) |    1.850 | Friday (4 days left) | 26,267 (up)      |                0.050 |               361.830 |                      20,604 |                      9 |

What this table says: the week of 2 Nov's own move, at today's higher India VIX and index, would cost Rs 65,946 a lot, not the Rs 50,421 it
cost then, because T1's strikes and the move both scale with sigma; the largest move of 2008-2026 would cost Rs 65,946 a lot.

Reported beside it, not part of the decision: the same three levels on a fresh position at other India VIX levels (NIFTY 25,044.65, 8-day
expiry, strikes 1.5 sigmas away on the 50-point grid, entry prices by row 77's formula at that India VIX). One row is one India VIX level.

| India VIX                      | strikes (put / call)   |   credit, Rs a lot |   loss at S1, Rs |   loss at S2, Rs |   loss at S3, Rs |   most lots within 20% at S2 |
|:-------------------------------|:-----------------------|-------------------:|-----------------:|-----------------:|-----------------:|-----------------------------:|
| 12                             | 24,400 / 25,700        |              1,853 |           46,803 |           46,803 |           15,559 |                            4 |
| 15                             | 24,200 / 25,900        |              1,987 |           57,346 |           57,346 |           18,503 |                            3 |
| 17.42 (the real week of 9 Nov) | 24,100 / 26,050        |              2,948 |           65,946 |           65,946 |           20,604 |                            3 |
| 20                             | 23,950 / 26,200        |              2,722 |           77,209 |           77,209 |           24,582 |                            2 |
| 25                             | 23,700 / 26,450        |              3,673 |          100,887 |          100,887 |           32,863 |                            1 |

What this table says: the same surprise, counted in sigmas, costs more rupees when India VIX is high, because the strikes sit further away
but the move is larger still; the lot count that survives it falls as India VIX rises.

## (D) The size: what the decision rule gives

One row is one part of the registered decision rule on the test capital. All-in is 5 lots: the margin at 11% of notional, Rs 179,069 a lot,
assumed, not SPAN.

| part                                                               |   rupees a lot |   most lots within 20% |
|:-------------------------------------------------------------------|---------------:|-----------------------:|
| (i) worst losing run of the real-price record                      |        -50,421 |                      3 |
| (ii) the largest move of 2008-2026 at the week of 9 Nov's position |        -65,946 |                      3 |
| all-in (margin)                                                    |                |                      5 |
| RISK-MANAGED SIZE (the smallest of the three, at least 1)          |                |                      3 |

What this table says: T1's risk-managed size on the test capital is 3 lots, down from the 4 the tracker carried. At that size the backtest made
about Rs 12,391 a month on all its weeks (Rs 953.1 a week a lot) and about Rs 13,502 a month since 2024 (Rs +1,038.6 a week a lot over 138
weeks); those are backtest figures, not forward ones. The worst case it is sized for, the largest move of 2008-2026 at today's market, would
cost Rs 197,837, 19.8% of capital.

## What this does not cover

Daily closes only: a move during the day can be worse than any close, and no stop is assumed (rows 94 and 95 found none that helps in both
halves). The stressed legs are priced by Black-Scholes at India VIX x 1.25, not by real quotes; a deep in-the-money leg is mostly worth its
intrinsic value, which this gets right, but a panicky market can quote wider. The moves are counted in India VIX sigmas, so the same
surprise is assumed to cost more rupees when India VIX is high. The largest move of 2008-2026 is not the largest possible move. Margin is
assumed at 11% of notional, not SPAN, and SEBI's extra expiry-day margin does not apply because T1 never holds expiry day. SENSEX (W4) is
not covered.
