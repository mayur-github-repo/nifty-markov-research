Does late-day selling reverse overnight, and does buying it make money after cost? NO.
Futures: about Rs +3,218 a month on the test capital at the risk-managed 1 lot, worst losing run (drawdown: the deepest fall of the running total)
Rs 131,035 (13% of capital). The bought call: Rs +35,392 a month at 8 lots in the graded model (worst run Rs 186,574, 19%), but on real
prices only Rs +6,006 at 4 lots (worst run Rs 161,327, 16%).

Every term is explained in plain words in GLOSSARY.md.

What was tested. When NIFTY fell more than 0.1% between 15:00 and 15:15, when brokers close their clients' intraday positions (row 54's
explanation of row 51's selling pattern), buy at the 15:29 close and sell at the next morning's open. If forced selling pushed the close
down, the morning should give it back. The control is the same purchase after a rise of the same size.

What happened. On the test years (2020 to May 2026, the half the verdict is read on) the trade after a fall gained 0.117% more by the next
open than after a rise, about 10.5 index points. That is 1.55 luck-wobbles (how many times bigger the gap is than chance alone moves it);
the gate needs 2, so it fails. The train years (2015-2019, the earlier half) lean the same way at 1.57.

What it means. As futures the fall-day trade made Rs +793 a lot after cost (1.80 luck-wobbles), an upper bound, since nobody can trade the
index's opening auction; any ordinary night already earns about 40% of that return. The bought call, modelled with row 50's decay, made Rs
+1,091; on the 255 fall nights with real option prices it made Rs +370 (1.83 luck-wobbles), within luck.

# Step 55 - does late-day selling reverse overnight? Buy at 15:29 after a 15:00-15:15 fall, sell next morning, against rise days

## The rule, frozen in this file's header before the run

```
ROADMAP ROW 55, AS REGISTERED 2026-10-01 BEFORE THIS OUTCOME WAS LOOKED AT (printed in the report as written)
| 55 | DOES LATE-DAY SELLING REVERSE OVERNIGHT? (a prediction of row 54's forced-selling explanation, registered
2026-10-01 before this outcome was looked at) | if the index falls more than 0.1% from the 15:00 close to the 15:15
close, buy at the 15:29 close and exit at the next day's open, and separately at the next day's 09:30 close;
control: days with a rise of the same size over the same window. If forced intraday selling pushes the close down,
the next open should recover it | `NIFTY 50_minute.csv`; row 51 never used the next day's open | TRAIN 2015-2019 /
TEST 2020-2026-05 | The discount broker futures cost, and as a bought at-the-money call using row 50's measured overnight
option decay | TEST next-open return after the fall beats the control by more than 2 luck-wobbles AND makes money
after cost | not run | PROPOSED, waits for row 50 |

THE RULE (expands row 55; written 2026-10-02 before any return in this file was computed; printed in the report as written)
    data       data/NIFTY 50_minute.csv, one-minute NIFTY spot. Bars are stamped by their opening minute: "the HH:MM
               close" is the close of the bar stamped HH:MM (the 15:29 bar covers 15:29:00-15:29:59); "the open" is the
               open of the 09:15 bar. mclib's clean-day rule: only bars from 09:15 to 15:30 count, and a day is clean
               with at least 300 of them (mclib.MIN_BARS).
    night      day t and day t+1, the next date in the minute file (any session, including the evening Muhurat
               sessions that lie outside 09:15-15:30). Both days must be clean; day t must hold its 15:00, 15:15 and
               15:29 bars and day t+1 its 09:15 and 09:30 bars. A night touching a day that is not clean is dropped
               and counted, and the nights either side are never joined into one longer night (row 50's convention).
    signal     r = day t's 15:15 close / its 15:00 close - 1. FALL day: r below -0.1% (a fall of more than 0.1%).
               RISE day, the control: r above +0.1%. Any other day: no trade. Exactly 0.1% either way is neither.
    trade      on FALL days, and separately on RISE days: buy at day t's 15:29 close; exit (1) at day t+1's open and,
               separately, (2) at day t+1's 09:30 close. The control is the same long trade, so the comparison is
               fall-days against rise-days.
    split      TRAIN = nights entered 2015-01-09 to 2019-12-31; TEST = nights entered 2020-01-01 to 2026-05-14.
               The file's last date, 2026-05-15, holds 246 bars, so it is not clean and the night into it is dropped.
               TEST decides.
    luck       the luck-wobble of the difference: Welch's two-sample t on the index returns in percent,
               (mean on fall days - mean on rise days) / sqrt(var_fall / n_fall + var_rise / n_rise). For futures it is
               the same before and after cost, since both kinds of day pay the same percent. The luck-wobble of one
               average is mean / (sd / sqrt(n)).
    unit       lot units: 75 (mclib.LOT, the project's lot) for nights entered before 2026-01-01, 65 from 2026-01-01
               (NSE's lot since the January 2026 contracts). Rupee figures are per lot at that night's own units.
    FUTURES    index futures, priced as the index: rupees per lot = (exit - entry) x units - costs.futures_round_trip
               (entry x units) at the discount broker, the trade's contract value. Percent after cost = rupees / (entry x units).
               No spread and no carry are charged (costs.py holds neither). The index's 09:15 open is computed from the
               stocks' pre-open auction prices; nobody can trade it and the futures open differs, so the next-open exit
               is an upper bound.
    OPTION     (graded) a bought at-the-money call, modelled with row 50's measured overnight option decay: the flat-
               night medians in results/50_overnight_decay.md lines 22-23. On the 94 ordinary test nights when the
               index opened within 0.1% of its 15:29 level, the straddle's first trade next morning was a median 0.9%
               ABOVE its 15:29 price; on the 20 of them in the one-minute workbook it was 3.9% below by 09:16 and 2.3%
               below by 09:30. Applied literally, to the call, on every kind of night:
                   call at the next open   = p x (1 + 0.009) + 0.5 x (index open - index 15:29 close)
                   call at the 09:30 close = p x (1 - 0.023) + 0.5 x (index 09:30 close - index 15:29 close)
               floored at zero, since a bought call cannot be worth less than nothing. Delta 0.5 is the project's
               at-the-money convention (rows 51 and 56). p, the call's price at 15:29, = s x the index's 15:29 close,
               where s is ONE number: the median over every TEST night with a real 15:29 price for the at-the-money
               call (REAL, below) of that price / the index's 15:29 close. s is a price level read before any outcome
               and is not fitted to returns. Row 50's 09:16 figure (3.9% below) is shown once, as the open exit a
               minute late, never the grade.
    opt cost   costs.option_round_trip(sale at exit x units, purchase at entry x units) at the discount broker, file 52's buyer
               bill (STT on the closing sale), PLUS an ASSUMED half-spread of Rs 0.50 a unit per side, 2 x 0.50 x units
               a trade. The same cost basis for the model and for real prices.
    REAL       (a labelled sensitivity, never the grade) the same call on real prices, TEST only.
               (a) nights entered 2020-01-01 to 2024-10-30: option_chain_loader.load_chain one-minute bars, nearest
               weekly expiry only, no bid or ask. Contract: the expiry in day t's file; if day t is that contract's
               last trading day (day t+1 falls after its expiry label), the night is skipped and counted, because the
               file holds no next-week contract. Strike: of the call strikes in day t's file, the one nearest the
               index's 15:29 close, ties to the lower. Entry: the close of its last trade at or before 15:29:59 on day t,
               which must be at or after 15:00. Exits on day t+1: (1) its first trade (the open of its first bar, NSE's
               official open on 99% of contract-days, rows 50 and 57), the literal reading of "the next day's open";
               (2) its first trade at or after 09:16:00, about a minute late, what a real order gets (row 57); (3) the
               close of its last trade at or before 09:30:59.
               (b) nights entered 2024-11-01 to 2026-05-13: NSE's daily file data/options/nifty_daily_panel.csv.gz,
               which has no minute prices. Contract: the nearest weekly expiry listed on day t that is also listed on
               day t+1; strike as (a); entry its `last` on day t (NSE's last traded price, the 15:29 trade); exit its
               `open` on day t+1 (the first trade). The leg must have traded on both days (contracts above 0), with
               last and open above 0; otherwise the night is skipped and counted.
    PASS       on TEST, for the next-open exit: (1) the FALL-day average return beats the RISE-day average by more
               than 2 luck-wobbles (the Welch t of fall minus rise above +2); AND (2) the FALL-day trade makes money
               after cost: its average rupees per trade after cost above zero. (2) is graded for each instrument. The
               row joins its two cost bases with "and", so the first-line answer is YES only if (1) holds and (2)
               holds for BOTH the futures and the modelled call; each instrument's own pass is stated beside it.
    sizing     the test capital, on the FALL-day next-open trade of each graded instrument. Futures margin: mclib.MARGIN_PCT
               (13%) of the TEST nights' average contract value; a bought call needs its premium, not margin.
               Risk-managed = the most whole lots whose worst losing run over the whole record (TRAIN and TEST) stays
               at or under 20% of capital (mclib.size_on_capital); all-in = the most lots the margin or premium
               allows. Rupees per month = the TEST total at that size / the TEST window's months.

KNOWN LIMITS, stated up front
    The index is not a futures price: the futures open differs from the index's auction open, and a futures price
    carries interest that a long holder gives up overnight (about 6.5% a year of the contract value per calendar day,
    row 17's convention), which is not charged here. The option model's delta is fixed at 0.5, so it ignores that a
    call gains faster than that on a big rise and loses slower on a big fall. Row 50's decay medians come from
    ordinary nights and from the straddle, not the call; nights over a weekend or into an expiry day decay more. The
    model's premium is one share of the index on every night, although the call costs less the day before expiry,
    and the train years had monthly options only. Real option prices have no bid or ask.

AMENDED 2026-10-02 AFTER THE FIRST RUN, on the coordinator's instruction (the owner's rule: realistic costs, never inflated)
    spread     the option spread is row 62's MEASURED half-spread (results/62_real_spread.md), costs.option_half_spread
               (minute, days to expiry), charged per unit on each side at the minute of that trade: Rs 0.50 in the 09:15
               minute (never quoted, kept cautious), Rs 0.125 from 09:16 to 09:19, Rs 0.10 on ordinary days from 09:20,
               Rs 0.075 the day before expiry, Rs 0.075 (Rs 0.025 from 14:00) on expiry day. It replaces the assumed
               Rs 0.50 in 'opt cost' everywhere. Days to expiry: file 36's calendar (as rows 51 and 56 used it) for the
               model, the contract's own expiry for real prices, counted in trading days (0 = expiry day). The half-
               spread that would erase each fall-day average is reported beside it. The rule, the split, the gate and the
               futures version are unchanged.
```

Added after the first run, never part of the grade: the 'every night' rows, the year table, the comparison of the model with real prices by
kind of night, the futures carry estimate, row 50's last-hour split on these nights, and the real-price rows of the sizing table. The rule,
the split and the gate were not changed.

Changed after the first run, on the coordinator's instruction (see AMENDED above): the option spread is row 62's measured one instead of the
assumed Rs 0.50 a side. At Rs 0.50 every option figure was about Rs 30 to 60 a trade lower, and no verdict changed.

## The nights

One row is one half of the record. A night is a day and the next trading day in the minute file.

- nights in the file: every pair of back-to-back dates; a count
- dropped: touches a day that is not clean: the day or the next day has fewer than 300 one-minute bars (Muhurat evenings, the one-hour
  Diwali sessions; two Saturday test sessions; the 2021-02-24 outage; the file's last, partial day); a count
- dropped: a needed bar is missing: no 15:00, 15:15 or 15:29 bar on the day, or no 09:15 or 09:30 bar next morning; a count
- fall days: kept nights when the index fell more than 0.1% from the 15:00 close to the 15:15 close; a count
- rise days: kept nights when it rose more than 0.1%, the control; a count
- neither: kept nights with a smaller move, when the rule does not trade; a count

| half   |   nights in the file |   dropped: touches a day that is not clean |   dropped: a needed bar is missing |   fall days |   rise days |   neither |
|:-------|---------------------:|-------------------------------------------:|-----------------------------------:|------------:|------------:|----------:|
| TRAIN  |                1,227 |                                         10 |                                  4 |         318 |         256 |       639 |
| TEST   |                1,581 |                                         19 |                                  0 |         310 |         318 |       934 |

What this table says: fall days are 26% of kept nights on the train years and 20% on the test years, rise days 21% and 20%; 33 of 2,808
nights were dropped.

## What the index did

One row is one kind of day in one half; each cell is the index's average move in points over one stretch of time on those nights. These are
moves of the index, not trade profits.

- nights: a count
- 15:00 to 15:15, points: the move that picks the day, the signal; index points
- 15:15 to 15:29, points: the move after the signal and before the purchase; index points
- 15:29 to the next open, points: the overnight move the trade holds to exit 1; index points
- 15:29 to the next 09:30 close, points: the same to exit 2; index points

| half and days    |   nights |   15:00 to 15:15, points |   15:15 to 15:29, points |   15:29 to the next open, points |   15:29 to the next 09:30 close, points |
|:-----------------|---------:|-------------------------:|-------------------------:|---------------------------------:|----------------------------------------:|
| TRAIN, fall days |      318 |                    -22.0 |                     +2.0 |                            +14.2 |                                    +7.3 |
| TRAIN, rise days |      256 |                    +20.5 |                     -0.8 |                             +8.3 |                                    +3.6 |
| TRAIN, neither   |      639 |                     -0.5 |                     +0.4 |                            +13.2 |                                    +8.7 |
| TEST, fall days  |      310 |                    -39.1 |                     +2.5 |                            +20.1 |                                   +17.1 |
| TEST, rise days  |      318 |                    +35.2 |                     +0.0 |                             +9.6 |                                    +3.2 |
| TEST, neither    |      934 |                     -0.4 |                     +0.2 |                            +16.2 |                                    +7.3 |

What this table says: on the test years the index rose 20.1 points overnight after a fall and 9.6 after a rise, against 16.2 on the other
nights, so a fall day sits only a little above an ordinary night and a rise day below it.

Worth noticing: after the 15:00-15:15 fall the index did not keep falling into the close. It moved +2.5 points from 15:15 to 15:29 on the
test years and +2.0 on the train years, so the purchase at 15:29 is not made at a pushed-down price.

## The gate, and the money as index futures

One row is one kind of day (fall days, rise days, the gap between them, which is the gate, or every night for reference), in one half, at
one exit, for the long trade as one NIFTY futures lot priced on the index.

- nights: a count
- after cost, % of contract value: average profit per trade after the futures round trip, which is 0.057% of the contract value (the index
  times the lot's units); percent
- after cost, Rs a lot: the same in rupees for one lot, 75 units before 2026 and 65 from January 2026; rupees
- luck-wobbles: the percent average divided by its luck-wobble, the amount chance alone moves it (the t-stat); above 2 is rarely luck. On a
  'fall minus rise' row it is Welch's version, for a gap between two groups, and it is the same before and after cost; a number
- nights that made money: nights with a profit after cost, out of all; a count and percent

| half, exit, days                         |   nights |   after cost, % of contract value |   after cost, Rs a lot |   luck-wobbles |   nights that made money |
|:-----------------------------------------|---------:|----------------------------------:|-----------------------:|---------------:|-------------------------:|
| TRAIN, next open, fall days              |      318 |                            +0.094 |                   +657 |          +4.13 |         207 of 318 (65%) |
| TRAIN, next open, rise days              |      256 |                            +0.030 |                   +211 |          +0.87 |         155 of 256 (61%) |
| TRAIN, next open, fall minus rise        |          |                            +0.064 |                   +447 |          +1.57 |                          |
| TRAIN, next open, every night            |    1,213 |                            +0.072 |                   +522 |          +5.33 |        790 of 1213 (65%) |
| TRAIN, next 09:30 close, fall days       |      318 |                            +0.025 |                   +136 |          +0.93 |         180 of 318 (57%) |
| TRAIN, next 09:30 close, rise days       |      256 |                            -0.021 |                   -138 |          -0.64 |         138 of 256 (54%) |
| TRAIN, next 09:30 close, fall minus rise |          |                            +0.046 |                   +274 |          +1.09 |                          |
| TRAIN, next 09:30 close, every night     |    1,213 |                            +0.019 |                   +132 |          +1.33 |        682 of 1213 (56%) |
| TEST, next open, fall days               |      310 |                            +0.091 |                   +793 |          +1.80 |         200 of 310 (65%) |
| TEST, next open, rise days               |      318 |                            -0.026 |                    -66 |          -0.47 |         183 of 318 (58%) |
| TEST, next open, fall minus rise         |          |                            +0.117 |                   +859 |          +1.55 |                          |
| TEST, next open, every night             |    1,562 |                            +0.037 |                   +380 |          +1.96 |        913 of 1562 (58%) |
| TEST, next 09:30 close, fall days        |      310 |                            +0.057 |                   +558 |          +1.05 |         179 of 310 (58%) |
| TEST, next 09:30 close, rise days        |      318 |                            -0.061 |                   -525 |          -1.00 |         175 of 318 (55%) |
| TEST, next 09:30 close, fall minus rise  |          |                            +0.118 |                 +1,083 |          +1.45 |                          |
| TEST, next 09:30 close, every night      |    1,562 |                            -0.007 |                   -153 |          -0.36 |        820 of 1562 (52%) |

What this table says: on the test years the trade after a fall beat the trade after a rise by +0.117% at the next open, 1.55 luck-wobbles,
short of the 2 the gate needs; at 09:30 by +0.118% (1.45).

Worth noticing: buying on every night made +0.037% after cost on the test years (1.96 luck-wobbles), about 40% of the +0.091% after a fall.
That part is the ordinary overnight rise rows 4 and 27 measured; the extra after a fall, measured against a rise, is the gap the gate finds
within luck.

Two limits on these futures figures. The index's 09:15 open is computed from the stocks' pre-open auction; nobody can trade it, and the
futures open differs, so the next-open exit is an upper bound. A futures price also carries interest that a long holder gives up overnight:
at row 17's 6.5% a year that is about Rs 349 a lot a fall-day trade on the test years, not charged here because costs.py does not hold it.

## Year by year on the test years

One row is one calendar year of the test half, at exit 1, the next open.

- fall nights: fall days that year; a count
- rise nights: rise days that year; a count
- fall minus rise, points: how much more the index rose overnight after a fall than after a rise; index points
- luck-wobbles: Welch's t of that gap, on returns in percent; a number
- futures after a fall, Rs a lot after cost: the fall-day trade's average profit that year; rupees

| year   |   fall nights |   rise nights |   fall minus rise, points |   luck-wobbles |   futures after a fall, Rs a lot after cost |
|:-------|--------------:|--------------:|--------------------------:|---------------:|--------------------------------------------:|
| 2020   |            66 |            67 |                     +43.7 |          +1.78 |                                      +1,741 |
| 2021   |            57 |            54 |                     +16.8 |          +1.05 |                                      +2,457 |
| 2022   |            61 |            64 |                      -5.3 |          -0.26 |                                        -374 |
| 2023   |            38 |            50 |                      +5.4 |          +0.48 |                                      +1,073 |
| 2024   |            37 |            45 |                     +22.7 |          +1.14 |                                      +2,483 |
| 2025   |            31 |            23 |                     +56.0 |          +0.96 |                                      -1,076 |
| 2026   |            20 |            15 |                    -136.2 |          -1.20 |                                      -4,274 |

What this table says: the gap is positive in 5 of 7 years and never reaches 2 luck-wobbles in any single year; the fall-day futures trade
lost money in 3 of 7 years.

Worth noticing: all five best fall-day nights of the test years came in the 2020 crash and rebound, between 23 March and 12 May 2020.

## The money as a bought at-the-money call, modelled with row 50's decay (graded)

How the model prices the call. At 15:29 the at-the-money call (the strike nearest the index) costs 0.554% of the index, the median real
price on 1,310 test nights. Next morning it is worth that price plus half the index move (delta, how far the option moves per index point,
0.5) plus row 50's decay: +0.9% of its price by the first trade, -2.3% by 09:30, never below zero. Cost: The discount broker's bill plus row 62's
measured spread (Rs 0.50 a unit in the 09:15 minute, Rs 0.10 at 15:29 and 09:30 on ordinary days).

One row is one kind of day (or the gap between fall and rise days), in one half, at one exit, for one bought call priced by the model.

- nights: a count
- after cost, Rs a lot: average profit per trade after cost for one lot; rupees
- luck-wobbles: the t-stat of that average; on a 'fall minus rise' row, Welch's t of the gap; a number
- nights that made money: nights with a profit after cost, out of all; a count and percent
- half-spread that erases it, Rs: the bid-ask half-spread (half the gap between the best price to buy and the best price to sell), per unit
  on each side, at which the average would be zero; rupees (fall-day rows only)

| half, exit, days                         |   nights |   after cost, Rs a lot |   luck-wobbles |   nights that made money |   half-spread that erases it, Rs |
|:-----------------------------------------|---------:|-----------------------:|---------------:|-------------------------:|---------------------------------:|
| TRAIN, next open, fall days              |      318 |                   +520 |          +6.82 |         221 of 318 (69%) |                             3.77 |
| TRAIN, next open, rise days              |      256 |                   +371 |          +4.43 |         175 of 256 (68%) |                                  |
| TRAIN, next open, fall minus rise        |          |                   +149 |          +1.31 |                          |                                  |
| TRAIN, next open, every night            |    1,213 |                   +493 |         +12.22 |        858 of 1213 (71%) |                                  |
| TRAIN, next 09:30 close, fall days       |      318 |                   +167 |          +1.80 |         188 of 318 (59%) |                             1.21 |
| TRAIN, next 09:30 close, rise days       |      256 |                    +87 |          +0.91 |         140 of 256 (55%) |                                  |
| TRAIN, next 09:30 close, fall minus rise |          |                    +80 |          +0.60 |                          |                                  |
| TRAIN, next 09:30 close, every night     |    1,213 |                   +199 |          +4.30 |        712 of 1213 (59%) |                                  |
| TEST, next open, fall days               |      310 |                 +1,091 |          +5.32 |         212 of 310 (68%) |                             7.63 |
| TEST, next open, rise days               |      318 |                   +746 |          +3.29 |         194 of 318 (61%) |                                  |
| TEST, next open, fall minus rise         |          |                   +344 |          +1.12 |                          |                                  |
| TEST, next open, every night             |    1,562 |                   +786 |          +8.60 |        997 of 1562 (64%) |                                  |
| TEST, next 09:30 close, fall days        |      310 |                   +772 |          +3.35 |         186 of 310 (60%) |                             5.28 |
| TEST, next 09:30 close, rise days        |      318 |                   +438 |          +2.07 |         185 of 318 (58%) |                                  |
| TEST, next 09:30 close, fall minus rise  |          |                   +334 |          +1.07 |                          |                                  |
| TEST, next 09:30 close, every night      |    1,562 |                   +352 |          +3.67 |        865 of 1562 (55%) |                                  |

What this table says: in the model the call makes money after a fall (Rs +1,091 a trade on the test years, 5.32 luck-wobbles), after a rise
and on every night alike (Rs +786); the gap between fall and rise days is Rs +344 at 1.12 luck-wobbles.

Which price the model sells at: the morning's first trade, through row 50's first-trade figure, so it carries the first trade's richness
that rows 50 and 57 found. At row 50's figure for a minute later (3.9% below the 15:29 price) the model makes Rs +784 a fall-day trade on
the test years (3.84 luck-wobbles).

## Sensitivity, never the grade: the same call on real option prices (test years)

The real at-the-money call of the nearest weekly expiry is bought at its 15:29 trade and sold next morning, one lot, at the same cost.
Minute chains cover 2020-01 to 2024-10 and skip nights that start on an expiry day (that day's file has no next-week contract); NSE's daily
file covers 2024-11 to 2026-05, at the first trade only.

The spread charged on every option trade in this report is row 62's measured one (costs.option_half_spread): Rs 0.50 a unit in the unquoted
09:15 minute, Rs 0.125 from 09:16, Rs 0.10 on ordinary days from 09:20 and Rs 0.075 to 0.025 near expiry, on each side at the minute of the
trade.

One row is one exit, on the test nights that have real prices for it.

- fall nights: fall days with a real price; a count
- fall: Rs a lot after cost: average profit per trade after a fall; rupees
- fall: luck-wobbles: the t-stat of that average; a number
- fall: the model on the same nights, Rs: what the graded model says for exactly those nights; rupees
- rise nights: rise days with a real price; a count
- rise: Rs a lot after cost: average profit per trade after a rise; rupees
- rise: luck-wobbles: the t-stat of that average; a number
- fall: half-spread that erases it, Rs: the half-spread per unit on each side at which the fall-day average would be zero; rupees
- fall minus rise, Rs: the gap between the two averages; rupees
- fall minus rise, luck-wobbles: Welch's t of that gap; a number

| sold at                                    |   fall nights |   fall: Rs a lot after cost |   fall: luck-wobbles |   fall: the model on the same nights, Rs |   rise nights |   rise: Rs a lot after cost |   rise: luck-wobbles |   fall: half-spread that erases it, Rs |   fall minus rise, Rs |   fall minus rise, luck-wobbles |
|:-------------------------------------------|--------------:|----------------------------:|---------------------:|-----------------------------------------:|--------------:|----------------------------:|---------------------:|---------------------------------------:|----------------------:|--------------------------------:|
| first trade, 2020-01 to 2026-05            |           255 |                        +370 |                +1.83 |                                   +1,106 |           248 |                        +168 |                +0.55 |                                   2.79 |                  +202 |                           +0.55 |
| first trade, 2020-01 to 2024-10            |           199 |                        +584 |                +2.85 |                                   +1,398 |           205 |                         +43 |                +0.20 |                                   4.19 |                  +541 |                           +1.81 |
| first trade from 09:16, 2020-01 to 2024-10 |           199 |                        +392 |                +1.56 |                                   +1,111 |           205 |                        -278 |                -1.12 |                                   2.72 |                  +670 |                           +1.90 |
| 09:30 close, 2020-01 to 2024-10            |           199 |                        +419 |                +1.47 |                                     +960 |           205 |                         +36 |                +0.13 |                                   2.88 |                  +383 |                           +0.98 |

What this table says: on real prices the fall-day call made Rs +370 a trade at the first trade (1.83 luck-wobbles) where the model says Rs
+1,106 for the same nights; sold from 09:16 it made Rs +392 (1.56).

Worth noticing: on the minute-chain years alone the first-trade sale cleared 2 luck-wobbles (Rs +584, 2.85), but that is the rich first
trade: a minute later the same nights made Rs +392 (1.56), and the 56 fall nights from 2024-11 on, at the first trade, made Rs -390.

Which price: the literal exit is the first trade, NSE's official open, which rows 50 and 57 found 4-14% richer than a minute later,
flattering anyone who sells at the open, as this buyer does; the realistic exit is the first trade from 09:16. Kept test nights without a
price: 252 of 1,562, 251 of them starting on an expiry day.

## Why the model is too kind

One row is one kind of night on the test years, over every kept night with a real price (fall days, rise days and the rest).

- nights: a count
- real 15:29 price, % of the index: the median at-the-money call price at 15:29; percent. The model uses 0.554% on every night
- real change beyond half the index move, % of its price: by the first trade next morning, the median of (price change minus half the index
  move) over the 15:29 price; the model puts it at +0.9% on every night; percent
- real, Rs a lot after cost: average profit of buying the call that night and selling at the first trade; rupees
- the model, Rs a lot after cost: the model on the same nights; rupees

| kind of night      |   nights |   real 15:29 price, % of the index |   real change beyond half the index move, % of its price |   real, Rs a lot after cost |   the model, Rs a lot after cost |
|:-------------------|---------:|-----------------------------------:|---------------------------------------------------------:|----------------------------:|---------------------------------:|
| ordinary           |      652 |                              0.580 |                                                     -5.9 |                        +276 |                             +834 |
| weekend or holiday |      327 |                              0.699 |                                                     -6.2 |                        +136 |                             +851 |
| into expiry        |      331 |                              0.351 |                                                    -14.4 |                        +139 |                             +749 |
| all                |    1,310 |                              0.554 |                                                     -7.4 |                        +206 |                             +817 |

What this table says: by the first trade the real call lost about 6% of its price beyond half the index move on ordinary nights and 14% into
an expiry day, where row 50's straddle figure, applied to the call, has it gaining 0.9%; the model overstates every kind of night.

Worth noticing: row 50's +0.9% was measured on the straddle (a call and a put together) on 2024-26 nights the index opened flat. On the 135
ordinary test nights that opened within 0.1% of 15:29, the real call's first trade was a median 1.0% below its 15:29 price; it loses more on
nights the index moves, which a fixed half-point per index point leaves out.

## What row 50 found, and whether row 55 agrees

Row 50, finished after this row was registered, found that the index tends to keep going overnight the way the last hour went (the 15:29
close against the 14:29 close), about 10 points a night: the opposite of a reversal. Row 55 does not agree in direction: after a 15:00-15:15
fall the next open was 10.5 points higher than after a rise on the test years, a lean toward reversal. But at 1.55 luck-wobbles it does not
overturn row 50 either.

Added after the run, never the grade: on these same nights, a down last hour was followed by a next open 14.0 points lower than an up last
hour on the test years (2.02 luck-wobbles); on the train years it opened 2.5 points higher (0.90 luck-wobbles). So row 50's continuation
shows on the test years here too, while the 15-minute window inside that hour leans the other way, within luck; 82% of test fall days also
had a down last hour.

## What this is worth on the test capital

One row is one position size on the test capital for the fall-day trade sold at the next open, for one version of the trade (the last two rows are
the real-price sensitivity, never the grade).

- lots: risk-managed is the most whole lots whose worst losing run since 2015 (since 2020 for the real-price rows) stays at or under 20% of
  capital; all-in is the most the margin (futures, 13% of the contract value) or the premium (a bought call) allows; a count
- margin or premium needed, Rs: what the position ties up; rupees
- profit per month, Rs: the test years' average month at that size, from the average trade and 4.1 fall-day trades a month; rupees
- worst losing run, Rs: the deepest fall of the running total at that size; rupees
- worst losing run, % of capital: the same as a share of the test capital; percent

| size                                                 |   lots |   margin or premium needed, Rs |   profit per month, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-----------------------------------------------------|-------:|-------------------------------:|-----------------------:|-----------------------:|---------------------------------:|
| futures, risk-managed                                |      1 |                        182,296 |                 +3,218 |               -131,035 |                               13 |
| futures, all-in                                      |      5 |                        911,480 |                +16,088 |               -655,176 |                               66 |
| bought call, the model, risk-managed                 |      8 |                         62,173 |                +35,392 |               -186,574 |                               19 |
| bought call, the model, all-in                       |    128 |                        994,775 |               +566,274 |             -2,985,179 |                              299 |
| bought call, real prices (sensitivity), risk-managed |      4 |                         35,298 |                 +6,006 |               -161,327 |                               16 |
| bought call, real prices (sensitivity), all-in       |    113 |                        997,178 |               +169,665 |             -4,557,500 |                              456 |

What this table says: at 1 futures lot the trade makes about Rs +3,218 a month with a worst run of Rs 131,035; the model's Rs +35,392 at 8
call lots shrinks to Rs +6,006 at 4 lots on real prices, sold at the rich first trade.

## Verdict

Gate 1 asked whether, on the test years, the trade after a fall gained more by the next open than the same trade after a rise, by more than
2 luck-wobbles. It gained +0.117% more, about 10.5 points, at 1.55 luck-wobbles, so it fails.

Gate 2 asked whether the fall-day trade made money after cost. As futures it made Rs +793 a lot a trade (1.80 luck-wobbles) and as the
modelled call Rs +1,091 (5.32), so it passes for both; a pass needs both gates.

FAIL. The futures version and the call version both fail on gate 1. On real prices over 2020-26 the fall-day call's profit is within luck
(1.83 luck-wobbles at the first trade), and so is its gap to rise days; on the 2020-24 minute chains alone it reaches 2.85 at the rich first
trade but 1.56 a minute later.

## The three things to take away

1. FAIL. A fall from 15:00 to 15:15 is followed by a slightly better night than a rise, about 10.5 points on the test years, but at 1.55
luck-wobbles chance could produce that. Forced selling at the close does not measurably reverse overnight; the data neither show it nor rule
it out.

2. Part of the money is the ordinary overnight rise: buying every night made +0.037% after cost, about 40% of the +0.091% after a fall, and
the extra after a fall is within luck. After the fall the index did not sink further into the close (+2.5 points from 15:15 to 15:29).

3. Row 50's decay, applied to a call, is far too kind: a real call loses about 6% of its price overnight beyond the index move, not a gain
of 0.9%. On real prices the fall-day call made Rs +370 a lot a trade at the first trade, about a third of the model figure for the same
nights, within luck.
