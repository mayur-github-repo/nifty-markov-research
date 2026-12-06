Does NIFTY's skew predict next week's return on 2009-2018, years never used for this question? NO.

The reported trade line, long NIFTY futures in the high-skew weeks, made about Rs 6,152 a month on the test capital after cost and carry at one
lot of 65; even one lot's worst losing run, Rs 292,789 (29% of capital), breaks the 20% limit.

# Row 69 - does NIFTY's skew predict next week's return? The clean re-test on monthly options, 2009-2019

Terms are explained in plain words in GLOSSARY.md (project root); the new ones are listed after this summary.

What was tested. At each week's last close (usually a Friday) from 2009 to January 2019, the script measured NIFTY's skew on the nearest
monthly options: how much dearer the 25-delta put is than the equally distant call. It used NSE's own closing prices and row 65's exact
recipe. It then asked whether a steeper skew was followed by a better week for the index. No row had measured a skew before 2019.

What happened. The index did a little better after steep-skew weeks, but not by more than luck: +0.12% a week per 0.10 of SKEW, a
luck-wobble (the t-stat: how many times bigger a result is than chance alone moves it) of 0.76 against a bar of 2. The high-skew third of
weeks beat the low-skew third by 0.29% a week, also inside luck. The answer is NO.

What it means for row 65's line. Row 65 saw +0.71% a week per 0.10 of SKEW in 2023-2026 after looking. This test would have passed 93-98% of
the time if that line were real at its size. The ten untouched years show about 17% of it, so row 65's line was most likely the luck of
looking. What no file here can check is an effect that lives only in weekly options, or only after 2019.

The new terms, in plain words (the rest are in GLOSSARY.md):

- implied volatility: the size of move an option's price charges for, found by running the price backwards through the Black-76 formula.
  Here it is kept in total units over the option's remaining life (w): 5% means the price expects a typical move of about 5% by expiry.
- skew (SKEW): how much more implied volatility the 25-delta put is charged than the 25-delta call, as a share of the at-the-money figure.
  0.17 means the put is charged 17% of the at-the-money volatility more than the call.
- delta: how much an option's price moves per point of the index. A 25-delta option moves about a quarter as much as the index; it sits
  about 0.674 implied deviations from the forward price.
- forward price (F): the index level the options themselves imply for expiry, F = strike + call price - put price at the at-the-money
  strike. z is a strike's distance from F counted in at-the-money implied deviations: ln(strike / F) / w.
- slope: how much next week's return changes, on average, for each step up in SKEW; fitted by least squares (the line that misses the weeks
  by the least, squared).
- luck-wobble (the t-stat): how many times bigger a result is than the amount chance alone moves it; above 2 is the bar.
- Newey-West: a way of computing the luck-wobble that allows neighbouring weeks to move together, so a run of similar weeks is not counted
  as many independent ones (4 weeks either side, Bartlett weights).
- days-left band: the trading days left to the option's expiry at the reading, in four groups: 5-10, 11-15, 16-20, 21 or more. A monthly
  reading's days left runs in a fixed cycle, so each band gets its own average return.
- thirds: each week is called low, middle or high skew against the weeks before it in the same band, never against itself or later weeks.
- worst losing run (drawdown): the largest fall of the running rupee total from a high point to a later low.

## The rule, as registered (row 69, printed as written)

The script stops if the registered cells of row 69 ever change (a SHA-256 check of its first seven cells). Below the row are the
measurements as implemented, fixed before any skew or return on these years was computed.

```
ROADMAP ROW 69, AS REGISTERED 2026-10-02 FROM research/skew-return-design.md BEFORE ANY SKEW OR RETURN ON THESE YEARS WAS COMPUTED
(printed as written, wrapped)

| 69 | DOES NIFTY'S SKEW PREDICT NEXT WEEK'S RETURN? The clean re-test, on monthly options from before weekly options
existed, of the line row 65 reported after looking (week's return +0.71% per 0.10 of weekly SKEW, luck-wobble +2.71,
TEST 2023-2026) (skew-return branch, research/skew-return-design.md, drafted 2026-10-02 before any skew or any return
on these years was computed) | once a week at the close of the week's last regular session: the last Monday-to-Friday
trading day of the calendar week in data/NIFTY 50_day.csv, the evening sessions 2010-11-05, 2014-10-23 and 2017-10-19
falling back to the trading day before. CONTRACT = the nearest expiry listed that day with at least 5 index trading
days after the reading day up to and including expiry (every expiry before 2019-02 is monthly; the labels 27-Feb-2014
and 29-Mar-2018 are read as 26-Feb-2014 and 28-Mar-2018). PRICES = FH_CLOSING_PRICE, NSE's official close, of options
with at least 10 contracts traded that day (FH_TOT_TRADED_QTY / FH_MARKET_LOT); never the settle price, the last
traded price or a thinner row. K = the strike nearest the index's official close among strikes whose call and put each
traded 10+ contracts (a tie goes to the lower); F = K + call - put; Black-76 undiscounted on F (d1 = ln(F/K)/w + w/2),
w = sigma x sqrt(time) solved by root-finding; w_ATM = the w of whichever of the pair is out of the money on F; the
strikes available to a wing are those whose out-of-the-money option on F (put below F, call at or above F) traded 10+
contracts; z = ln(K/F)/w_ATM; w read at z = -0.674 and +0.674 by straight-line interpolation in z between the
available strikes immediately below and above each point, never extrapolated, missing if those two are more than 1.0
apart in z; SKEW = (w_put - w_call)/w_ATM; a week with any of the six options missing or giving no w is missing
(counted, never filled). TARGET = ln(next reading day's official index close / this reading day's). BAND = trading
days left at the reading: 5-10, 11-15, 16-20, 21 or more. Reported, not graded: the slope and the thirds without
bands; the slope with the reading day's own return, the reading week's own return and a turn-of-month flag (target
week holds the month's last trading day) as controls; the halves 2009-2013 and 2014-2019; SKEW's level by year, each
wing (put and call), and the put-over-call price ratio at the two points; the thin years 2001-06 to 2008-12 by the
same rule; the trade line in the cost column | data/options/kaggle_amogharyan10/NIFTY_options.csv (NSE's daily
records; amogharyan10 v1, MIT), read after the cleaning in its MANIFEST.txt (drop the 182,514 blank-market rows; keep
the larger-volume copy of the 2001-2008 duplicate contract-days); the index from data/NIFTY 50_day.csv, never the
file's FH_UNDERLYING_VALUE | GRADED: reading days 2009-01-02 to 2019-01-18, 525 weeks, 524 valid on the coverage count
(2009-01-23, a roll week, missing: no put strike at or below its 25-delta point traded 10 contracts; the count checked
that the six options traded, not that each close gives a w, so phase 2 may lose a few more weeks); the last target
week ends 2019-01-25, before weekly options (2019-02-11) and the project's other option files (2019-02 on). 2009 is
the first year the 25-delta strikes traded on almost every week-end (98%; 100% each year after). No fitted parameter,
so no TRAIN: the thirds are scored from 2010-01-08 (472 weeks) after 52 valid weeks set the first cut points. The thin
years 2001-06 to 2008-12 (395 weeks, 200 valid; most roll weeks and 2008's most volatile weeks missing) are shown
apart, never graded | the slope and the thirds: none, a forecast. The trade line, reported not graded: long one lot of
NIFTY futures from the reading close to the next in top-third weeks; profit a week = the target return - the futures
carry (6.5% a year x calendar days held / 365, row 17's figure) - costs.futures_round_trip on the contract value
(0.0568%), half on entry and half on exit; back-to-back top-third weeks keep the position; a held position crossing a
monthly expiry pays one round trip for the roll; per week and in rupees on the test capital at the risk-managed (worst
losing run within 20% of capital) and all-in sizes | BOTH: (1) next-week return = a band intercept + b SKEW, least
squares on all valid graded weeks; b > 0 with a Newey-West luck-wobble (Bartlett, 4 lags) above 2; (2) each week from
2010-01-08 is placed by SKEW against the one-third and two-thirds points of the same-band weeks among the previous 156
valid weeks (never its own or a later week), and the average next-week return of top-third weeks minus bottom-third
weeks is above zero. POWER: 524 weeks for the slope, 472 for the thirds (about 157 a third). The weekly wobble comes
from outside the graded weeks, since none of their returns may be computed first: 2.3% realised in 2020-2026
(research/vol-skew-design.md 6.3) to 2.8% implied by this file's at-the-money prices for 2009-2019 (India VIX: 3.0%).
The slope's luck-wobble is then 0.10-0.12% a week per standard deviation of SKEW within its band, so a slope of
0.20-0.25% a week per standard deviation passes half the time and 0.29-0.35% four times in five (about 0.4-0.5% per
0.10 of SKEW if monthly SKEW wobbles about 0.05, as row 65's weekly SKEW did); the top-minus-bottom-third gap wobbles
0.26-0.32% a week, so 0.52-0.63% would be 2 wobbles. Simulated on the graded design with its bands (3,000 histories,
no data): with no effect both gates pass 3% of the time; at row 65's reported size, 0.37% a week per standard
deviation, 86-95%; at half that size, 32-45%. Row 65's line was found after looking, so expect less than its size.
Step zero, before any skew-return figure: measure the graded weeks' wobble and SKEW's wobble within band and restate
this line; nothing in the rules changes with it | not run | PROPOSED (registered 2026-10-02 from
research/skew-return-design.md before any skew or return on these years was computed; the design's three additions,
days-to-expiry bands, futures carry in the trade line, and the 10-contract floor with the evening-session rule,
accepted) |

THE MEASUREMENTS, AS IMPLEMENTED (fixed 2026-10-02 from row 69 and research/skew-return-design.md before any skew or
return on these years was computed; nothing below changes with the data)
    cleaning   NIFTY_options.csv: drop the rows with a blank FH_MARKET_TYPE; of the 2001-2008 duplicate contract-days keep
               the copy with the larger FH_TOT_TRADED_QTY (units). The MANIFEST's counts are asserted. Expiry labels
               27-Feb-2014 and 29-Mar-2018 are read as 26-Feb-2014 and 28-Mar-2018. Contracts = FH_TOT_TRADED_QTY /
               FH_MARKET_LOT. Only FH_CLOSING_PRICE is a price input; FH_LAST_TRADED_PRICE is read only for the check that
               a close is an average; FH_SETTLE_PRICE and FH_UNDERLYING_VALUE are never read.
    index      data/NIFTY 50_day.csv, official closes. Its rows are the index trading days (weekend sessions included
               in counts of days left).
    reading    the last Monday-to-Friday row of each Monday-to-Sunday week, after removing the evening sessions
               2010-11-05, 2014-10-23 and 2017-10-19 (each falls back to the trading day before, asserted).
    contract   the nearest expiry listed that day (any row of that day, expiry after the day) with at least 5 index
               trading days after the reading day up to and including expiry. A roll week is one where that is not the
               nearest listed expiry.
    prices     FH_CLOSING_PRICE of options with at least 10 contracts traded that day on that contract; nothing else.
    skew       row 65's arithmetic on one closing reading: K = the strike nearest the index close among strikes whose call
               and put each traded 10+ (a tie goes to the lower); F = K + call - put; Black-76 undiscounted on F, w solved
               by root-finding (65_vol_skew.solve_w); w_ATM from whichever of the pair is out of the money on F. The
               strikes available to the wings are those whose out-of-the-money option on F (put below F, call at or above)
               traded 10+, one list for both wings. Each point F x exp(-/+0.674 w_ATM) takes the available strike at or
               below it and the one above it (never one further out, never extrapolated); missing if those two are more
               than 1.0 apart in z = ln(K/F)/w_ATM; w at the point = the straight line in z between them
               (65_vol_skew.w_at). SKEW = (w_put - w_call)/w_ATM; put wing = (w_put - w_ATM)/w_ATM; call wing = (w_call -
               w_ATM)/w_ATM; price ratio = the put's price at z = -0.674 over the call's at +0.674, each the straight line
               between the bracketing prices when both brackets are on the out-of-the-money side. Any of the six options
               missing or giving no w: the week is missing, counted with its reason, never filled.
    target     ln(next reading day's index close / this reading day's).
    band       trading days left at the reading: 5-10, 11-15, 16-20, 21 or more.
    gate 1     next-week return = one intercept per band + b SKEW, least squares on every valid graded week (reading days
               2009-01-02 to 2019-01-18) in date order; luck-wobble = b over its Newey-West standard error (Bartlett, 4
               lags, 65_vol_skew.ols_nw). YES if b > 0 and the luck-wobble is above 2.
    gate 2     each valid week from 2010-01-08 is placed by SKEW against the one-third and two-thirds points (numpy's
               linear quantiles) of the SKEW of the same-band weeks among the previous 156 valid graded weeks (2009 on;
               never its own or a later week; fewer than 156 until the pool fills): bottom if below the first point, top
               if above the second, middle otherwise. YES if the average next-week return of the top-third weeks minus that
               of the bottom-third weeks is above zero.
    verdict    YES only if both gates say YES.
    reported   not graded: the plain slope (one intercept) and plain thirds (no bands); the banded slope with three
               controls added: the reading day's own return (index close against the previous index row), the reading
               week's own return (against the previous reading day) and a turn-of-month flag (the target week holds the
               last index row of a calendar month); the halves 2009-2013 and 2014-2019 (slope refitted in each; thirds as
               placed above, split by date); SKEW, each wing and the price ratio by year; the thin years: reading days
               2001-06-08 to 2008-12-26, the same measurement, slope and thirds, the thirds' pool being the previous 156
               valid thin-year weeks and scoring starting at the 53rd valid one, shown apart and never graded.
    trade      reported, not graded: long NIFTY futures from the reading close to the next reading close in every top-third
               week of gate 2 (2010-01-08 on). Back-to-back top-third weeks keep the position. The future bought at entry is
               the contract the reading used (the nearest with 5 or more trading days left), so one week never reaches its
               expiry; a run still held when its contract expires (expiry before the run's exit day, or on a reading day
               the run continues past) rolls into the next monthly, one round trip each time. Profit a week = the target
               return - carry (6.5% a year x calendar days held / 365) - costs.futures_round_trip as a share of the
               contract value (0.0568%), half on entry, half on exit, a full one per roll. The registry's return is the
               log return and it is used as registered.
    rupees     percent results applied to TODAY's contract value: one lot of 65 units x the mean of the last 60 closes in
               data/NIFTY 50_day.csv. Margin 13% of the contract value (mclib.MARGIN_PCT, an assumption, not a SPAN run).
               Risk-managed = the most whole lots whose worst losing run over the trade weeks in date order stays at or
               under 20% of the test capital (mclib.size_on_capital); if one lot already breaks it, that is said. All-in = the
               most lots the margin allows. Profit a month = the total over the scored weeks / the scored weeks x 52 / 12.
    step zero  before any skew-return figure: the wobble (standard deviation) of the graded weeks' return, SKEW's wobble
               within band (around its band means) and its week-to-week carry-over; the registered power line restated
               with them. Saved once to data/options/kaggle_amogharyan10/cache/row69_step0_record.json; every later run
               re-derives it and stops if it differs. Nothing in the rules changes with it.
```

## Step zero, done before any skew-return figure

Row 69 asked for one measurement before anything was related to anything: how much the graded weeks' return wobbles, and how much SKEW
wobbles within its band. With them the registered power line is restated. Nothing in the rules changes with it.

One row is one input to the power check (how big a real effect would have to be for this test to see it): the figure registered, and the
figure measured on the graded weeks.

- input: the quantity; a wobble is a standard deviation; 'per wobble of SKEW' means per one standard deviation of SKEW within its days-left
  band
- registered: the value row 69 assumed, from outside the graded weeks
- measured on the graded weeks: the value on the 2009-01-02 to 2019-01-18 weeks, before any skew-return figure

| input | registered | measured on the graded weeks |
|:---|:---|:---|
| weeks for the slope (valid graded weeks) | 524 | 524 of 525 |
| weeks for the thirds (from 2010-01-08) | 472 | 472 |
| weeks in each days-left band: 5-10 / 11-15 / 16-20 / 21 or more | 125 / 122 / 122 / 156 (with the lost week) | 125 / 122 / 122 / 155 |
| roll weeks (the next month's contract is read) | 118 | 118 |
| wobble of the weekly return, % | 2.3-2.8 | 2.45 |
| at-the-money implied one-week move, %, the typical size (root of the average square) | 2.8 | 2.78 |
| SKEW: middle value / wobble | not known before | 0.167 / 0.062 |
| SKEW's wobble within its band | about 0.05 (row 65's weekly SKEW) | 0.060 |
| SKEW's week-to-week carry-over (1 = all of it is still there next week, 0 = none) | 0.7 (in the simulation) | +0.69 |
| slope's luck-wobble, % a week per wobble of SKEW | 0.10-0.12 | 0.107 |
| slope that passes half the time, % a week per wobble (per 0.10 of SKEW) | 0.20-0.25 (0.4-0.5) | 0.214 (0.355) |
| slope that passes four times in five, % a week per wobble (per 0.10 of SKEW) | 0.29-0.35 | 0.305 (0.505) |
| wobble of the top-minus-bottom-third gap, % a week (two wobbles) | 0.26-0.32 (0.52-0.63) | 0.277 (0.553) |
| chance the slope gate passes if row 65's line is real at its size, 0.37% a week per wobble | 86-95% | 93% |
| the same at half that size | 32-45% | 39% |
| row 65's 0.71% per 0.10 of SKEW, read in this SKEW's wobble: % a week per wobble, and the chance | not computed | 0.428, 98% |

What this table says: the graded weeks look as registered: the weekly return wobbles 2.45% and the slope gate needs about 0.21% a week per
wobble of SKEW to pass half the time.

Worth noticing: SKEW wobbles 0.060 within its band, a little more than the 0.05 assumed, so 0.10 of SKEW is 1.66 wobbles of it and the
half-the-time bar is about 0.36% a week per 0.10 of SKEW, a little below the registered 0.4-0.5%.

The chances in the last three rows use the bell curve: a true slope worth x luck-wobbles is measured at x give or take 1, so it passes as
often as that lands above 2. The design's simulation (3,000 histories, four bands, SKEW carrying over 0.7) gave 86-95% and 32-45%; the
measured chances fall inside those ranges.

Timing: the step-zero record (data/options/kaggle_amogharyan10/cache/row69_step0_record.json) was saved at 2026-10-02 11:30:10 on the
script's clock, before any slope, third or trade was computed. Every later run re-derives it and stops if a figure differs.

## The weeks: used and lost

The option file was cleaned as its MANIFEST says, and the script asserts the MANIFEST's counts: 8,704,653 rows read, 182,514 blank rows
dropped, 49,426 duplicate copies removed (48,706 contract-days, all in 2001, 2002, 2005, 2007, 2008), 8,472,713 rows left.

One row is one calendar year of graded reading weeks (each week's last regular session), on the nearest monthly contract with at least 5
trading days left.

- year: the calendar year of the reading day
- reading weeks: weeks whose last regular session fell in that year
- valid weeks: weeks with a SKEW reading (all six options traded 10+ contracts and gave an implied deviation)
- middle SKEW: the middle week's SKEW: (25-delta put's w - 25-delta call's w) / at-the-money w; no unit
- SKEW's wobble: its standard deviation from week to week within the year; no unit
- put wing: how much more the 25-delta put is charged than the at-the-money option, as a share of it, middle week
- call wing: the same for the 25-delta call (negative = charged less), middle week
- put price over call price: the model-free check: the 25-delta put's price over the 25-delta call's, middle week
- middle at-the-money w, %: the at-the-money implied move to expiry, percent of the index, middle week
- wing closes all averaged, %: share of valid weeks in which all four wing closes differ from that option's last trade, so each is NSE's
  late-session average rather than one stale print
- thinnest wing option, contracts: contracts traded that day by the least-traded of the four wing options, middle week

| year | reading weeks | valid weeks | middle SKEW | SKEW's wobble | put wing | call wing | put price over call price | middle at-the-money w, % | wing closes all averaged, % | thinnest wing option, contracts |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2009 | 53 | 52 | 0.174 | 0.058 | +0.102 | -0.063 | 1.34 | 8.2 | 92 | 8,866 |
| 2010 | 52 | 52 | 0.197 | 0.071 | +0.129 | -0.075 | 1.41 | 4.8 | 100 | 80,502 |
| 2011 | 52 | 52 | 0.156 | 0.065 | +0.107 | -0.055 | 1.31 | 5.1 | 100 | 151,802 |
| 2012 | 52 | 52 | 0.134 | 0.049 | +0.080 | -0.051 | 1.27 | 4.6 | 96 | 155,575 |
| 2013 | 52 | 52 | 0.133 | 0.062 | +0.093 | -0.049 | 1.28 | 4.3 | 92 | 78,558 |
| 2014 | 52 | 52 | 0.125 | 0.043 | +0.076 | -0.049 | 1.26 | 3.4 | 94 | 6,672 |
| 2015 | 52 | 52 | 0.151 | 0.055 | +0.090 | -0.065 | 1.35 | 4.2 | 94 | 3,968 |
| 2016 | 53 | 53 | 0.183 | 0.048 | +0.107 | -0.067 | 1.39 | 3.8 | 94 | 3,188 |
| 2017 | 52 | 52 | 0.198 | 0.041 | +0.115 | -0.070 | 1.48 | 2.8 | 96 | 4,318 |
| 2018 | 52 | 52 | 0.227 | 0.043 | +0.134 | -0.098 | 1.57 | 3.3 | 94 | 2,330 |
| 2019 (to 01-18) | 3 | 3 | 0.189 | 0.010 | +0.098 | -0.091 | 1.45 | 3.3 | 100 | 2,410 |

What this table says: NIFTY's monthly put is charged 13-23% of the at-the-money volatility more than the call at 25 delta in the middle week
of every full graded year, and 95% of wing prices are late-session averages.

Worth noticing: SKEW was lowest in 2014 (0.125) and highest in 2018 (0.227), while the at-the-money price fell from 4.7% a month in
2010-2013 to 3.1% in 2017-2018: the tilt steepened as the market calmed.

One row is one graded week that has no SKEW reading.

- reading day: the week's last regular session
- days-left band: trading days to expiry at the reading, grouped
- trading days left: index trading days after the reading day up to and including expiry
- roll week: yes if the nearest monthly had under 5 days left, so the next month was read
- why it is missing: the first rule that failed

| reading day | days-left band | trading days left | roll week | why it is missing |
|---:|:---|---:|:---|:---|
| 2009-01-23 | 21 or more | 22 | yes | no strike at or below the 25-delta put point traded 10 contracts |

What this table says: of 525 graded weeks only one is lost, the roll week of 2009-01-23, as the design's count said; no week was lost to a
close that gives no implied deviation.

One row is one reason a thin-year week (2001-06 to 2008-12, shown apart, never graded) has no SKEW reading, with every lost week listed.

- reason: the side that failed: no strike traded 10 contracts at or beyond the 25-delta point, or the two strikes either side were more than
  1.0 apart in z, or no at-the-money pair traded
- weeks lost: how many reading weeks
- the weeks (reading days): each lost week's last regular session

| reason | weeks lost | the weeks (reading days) |
|:---|---:|---:|
| call point not covered | 126 | 2001-11-15, 2001-12-07, 2002-02-01, 2002-02-15, 2002-03-15, 2002-06-14, 2002-11-22, 2002-11-29, 2002-12-06, 2002-12-13, 2002-12-20, 2002-12-27, 2003-01-03, 2003-02-21, 2003-06-06, 2003-06-20, 2003-06-27, 2003-07-04, 2003-07-11, 2003-07-25, 2003-08-01, 2003-08-08, 2003-08-14, 2003-08-29, 2003-09-05, 2003-09-26, 2003-10-03, 2003-10-10, 2003-10-17, 2003-10-31, 2003-11-07, 2003-11-28, 2003-12-05, 2003-12-12, 2003-12-19, 2003-12-26, 2004-01-02, 2004-01-09, 2004-04-23, 2004-07-23, 2004-07-30, 2004-08-06, 2004-09-03, 2004-09-10, 2004-09-17, 2004-09-24, 2004-10-01, 2004-10-08, 2004-10-21, 2004-10-29, 2004-11-05, 2004-11-12, 2004-11-19, 2004-11-25, 2004-12-03, 2004-12-24, 2004-12-31, 2005-02-18, 2005-02-25, 2005-03-04, 2005-03-11, 2005-06-17, 2005-07-22, 2005-07-29, 2005-08-19, 2005-09-09, 2005-11-25, 2005-12-02, 2005-12-09, 2005-12-30, 2006-01-06, 2006-01-20, 2006-01-27, 2006-02-17, 2006-02-24, 2006-03-03, 2006-03-10, 2006-03-17, 2006-03-24, 2006-03-31, 2006-04-21, 2006-05-05, 2006-08-04, 2006-08-11, 2006-08-18, 2006-08-25, 2006-09-01, 2006-09-08, 2006-09-15, 2006-09-22, 2006-09-29, 2006-10-06, 2006-10-13, 2006-10-20, 2006-10-27, 2006-11-03, 2006-11-10, 2006-11-17, 2006-11-24, 2006-12-01, 2006-12-29, 2007-01-05, 2007-01-12, 2007-01-19, 2007-01-25, 2007-02-02, 2007-02-15, 2007-04-20, 2007-04-27, 2007-05-04, 2007-05-18, 2007-05-25, 2007-06-01, 2007-06-22, 2007-06-29, 2007-07-06, 2007-07-13, 2007-07-20, 2007-09-21, 2007-09-28, 2007-10-05, 2007-10-26, 2007-11-02, 2007-12-07, 2008-01-04, 2008-12-19 |
| put point not covered | 54 | 2001-06-15, 2001-08-24, 2001-09-14, 2001-10-19, 2001-12-14, 2001-12-21, 2002-01-18, 2002-03-08, 2002-03-22, 2002-04-19, 2002-05-24, 2002-05-31, 2002-07-19, 2002-07-26, 2002-08-02, 2002-09-13, 2002-10-04, 2002-10-25, 2003-01-24, 2003-03-07, 2003-04-11, 2003-04-17, 2003-04-25, 2003-09-19, 2004-01-23, 2004-02-27, 2004-03-19, 2004-03-26, 2004-04-30, 2004-06-18, 2005-01-20, 2005-04-15, 2005-04-22, 2005-04-29, 2005-10-28, 2006-05-19, 2006-05-26, 2006-06-02, 2006-06-09, 2007-02-23, 2007-03-02, 2007-03-16, 2007-08-17, 2007-08-24, 2008-03-07, 2008-03-19, 2008-06-20, 2008-06-27, 2008-07-04, 2008-09-26, 2008-10-03, 2008-10-10, 2008-10-17, 2008-10-24 |
| both points not covered | 10 | 2001-07-20, 2001-09-21, 2001-11-29, 2002-02-22, 2002-08-23, 2002-09-20, 2003-05-23, 2003-08-22, 2004-02-20, 2004-05-14 |
| no at-the-money pair | 5 | 2001-06-22, 2001-11-23, 2002-01-25, 2002-06-21, 2003-11-21 |

What this table says: 195 of 395 thin-year weeks are lost; in 2003-2007 112 of the 143 losses were for want of a traded call strike beyond
the 25-delta call point, as the design found.

Worth noticing: in 2008 the losses moved to the put side (10 put, 2 call), in that year's falls: the weeks a skew-return test most needs are
the ones the thin years cannot read.

## The gate: does SKEW predict next week's return?

One row is one version of the two measurements: the slope of next week's return on SKEW, and the gap between high-skew and low-skew weeks.
Only the first row is graded.

- version: which weeks, and how the fit treats the days-left bands; only the first row is graded
- weeks: valid weeks in the fit
- slope per 0.10 of SKEW, % a week: how much more NIFTY returned the next week, on average, when SKEW was 0.10 higher (row 65's unit: +0.71)
- per wobble of SKEW, % a week: the same per one standard deviation of SKEW in those weeks (around its band averages; overall for the plain
  row), the unit of the power line
- Newey-West luck-wobble: the slope over its luck-wobble, allowing neighbouring weeks to move together; above +2 passes
- weeks placed in thirds: weeks the thirds rule scored (from 2010-01-08; thin years from their 53rd valid week)
- top minus bottom third, % a week: the average next-week return of the high-skew third minus that of the low-skew third
- luck-wobble of the gap: the gap over its luck-wobble (the two groups' weeks treated as independent)

| version | weeks | slope per 0.10 of SKEW, % a week | per wobble of SKEW, % a week | Newey-West luck-wobble | weeks placed in thirds | top minus bottom third, % a week | luck-wobble of the gap |
|:---|---:|---:|---:|---:|---:|---:|---:|
| GRADED: one average per days-left band, 2009-2019 | 524 | +0.121 | +0.073 | +0.76 | 472 | +0.286 | +1.23 |
| plain: one average for all weeks, thirds without bands | 524 | +0.088 | +0.055 | +0.56 | 472 | +0.158 | +0.68 |
| graded fit plus the three controls | 524 | +0.132 | +0.080 | +0.84 | n/a | n/a | n/a |
| half: 2009-2013 (100-point strike grid) | 260 | +0.236 | +0.153 | +1.06 | 208 | +0.510 | +1.27 |
| half: 2014-2019 (50-point strike grid) | 264 | -0.031 | -0.017 | -0.13 | 264 | +0.102 | +0.31 |
| THIN YEARS 2001-06 to 2008-12, shown apart, never graded | 200 | +0.087 | +0.099 | +0.38 | 148 | +2.172 | +1.57 |

What this table says: on the graded weeks the slope is small and inside luck (+0.76), and no version reaches 2.

Worth noticing: the slope lives in the first half (+0.24% per 0.10) and is gone in the second (-0.03%), when SKEW was steepest.

Gate 1 asked whether next week's return rises with SKEW by more than luck would explain, once each days-left band has its own average. It
rose 0.12% a week per 0.10 of SKEW across 524 weeks, 0.76 luck-wobbles, below the bar of 2, so it fails.

One row is one group of scored weeks, placed by their SKEW against earlier same-band weeks only.

- group: where the week's SKEW fell against the one-third and two-thirds points of the same-band weeks among the previous 156 valid weeks
- weeks: scored weeks in the group, 2010-01-08 to 2019-01-18
- average SKEW: the group's average SKEW; no unit
- average next-week return, %: NIFTY's return over the following week, averaged (official closes; the log return, for moves this size almost
  the same as the percent change)
- weeks the index rose, %: share of the group's weeks in which NIFTY ended the next week higher

| group | weeks | average SKEW | average next-week return, % | weeks the index rose, % |
|:---|---:|---:|---:|---:|
| low skew (bottom third) | 140 | 0.106 | +0.080 | 51 |
| middle third | 135 | 0.157 | -0.082 | 51 |
| high skew (top third) | 197 | 0.225 | +0.366 | 62 |
| all scored weeks | 472 | 0.170 | +0.153 | 56 |
| high minus low (GATE 2) | n/a | n/a | +0.286 | n/a |

What this table says: high-skew weeks were followed by +0.37% and low-skew weeks by +0.08%, a gap of +0.29% a week at 1.23 luck-wobbles.

Worth noticing: the thirds are uneven (197 high, 135 middle, 140 low) because SKEW trended: cut points from the three years before lag a
SKEW that fell in 2011-2014 and rose in 2015-2018.

Gate 2 asked whether the high-skew third of weeks returned more the next week than the low-skew third. It did, by 0.29% a week across 472
scored weeks, so it passes; the design says this gate guards against a slope made by a few weeks, not against luck.

Both gates had to pass. Gate 1 failed and gate 2 passed, so the answer is NO.

Against row 65's size. Row 65's +0.71% per 0.10 of SKEW sits 3.7 luck-wobbles above the graded slope, so these years reject it at its
reported size. They cannot rule out a small effect: two luck-wobbles either side of the slope run from -0.20% to +0.44% a week per 0.10 of
SKEW.

## Reported beside, not graded

One row is one input of the graded fit with the three registered controls added.

- term: one input of the fit (each days-left band also has its own average, not shown)
- what it measures: the unit of the size
- size: its fitted effect on next week's return
- Newey-West luck-wobble: the size over its luck-wobble; beyond 2 either way is more than luck

| term | what it measures | size | Newey-West luck-wobble |
|:---|:---|---:|---:|
| SKEW | % a week per 0.10 of SKEW | +0.132 | +0.84 |
| the reading day's own return | % next week per 1% move on the reading day | +0.308 | +2.70 |
| the reading week's own return | % next week per 1% move in the week just ended | -0.039 | -0.67 |
| turn-of-month flag | % a week more when the next week holds the month's last trading day | +0.318 | +0.95 |

What this table says: the controls leave the SKEW slope where it was (+0.13% per 0.10, against +0.12% without them), so stale wing prices on
a moving day are not hiding or making a skew effect.

Worth noticing: the reading day's own move carries into the next week (+2.70 luck-wobbles). README notes that NSE's official close, a
30-minute average, inflates day-to-day carry-over by construction, so this is not a trade on its own.

One row is one calendar year of the thin years (2001-06 to 2008-12), measured by the same rule, shown apart and never graded.

- year: the calendar year of the reading day
- reading weeks: weeks whose last regular session fell in that year
- valid weeks: weeks with a SKEW reading (all six options traded 10+ contracts and gave an implied deviation)
- middle SKEW: the middle week's SKEW: (25-delta put's w - 25-delta call's w) / at-the-money w; no unit
- SKEW's wobble: its standard deviation from week to week within the year; no unit
- put wing: how much more the 25-delta put is charged than the at-the-money option, as a share of it, middle week
- call wing: the same for the 25-delta call (negative = charged less), middle week
- put price over call price: the model-free check: the 25-delta put's price over the 25-delta call's, middle week
- middle at-the-money w, %: the at-the-money implied move to expiry, percent of the index, middle week
- wing closes all averaged, %: share of valid weeks in which all four wing closes differ from that option's last trade, so each is NSE's
  late-session average rather than one stale print
- thinnest wing option, contracts: contracts traded that day by the least-traded of the four wing options, middle week

| year | reading weeks | valid weeks | middle SKEW | SKEW's wobble | put wing | call wing | put price over call price | middle at-the-money w, % | wing closes all averaged, % | thinnest wing option, contracts |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 2001 (from June) | 30 | 17 | -0.013 | 0.076 | +0.021 | +0.028 | 0.98 | 4.5 | 24 | 29 |
| 2002 | 52 | 25 | -0.002 | 0.092 | +0.010 | +0.020 | 0.99 | 3.5 | 40 | 38 |
| 2003 | 52 | 19 | 0.018 | 0.050 | -0.001 | -0.002 | 1.00 | 3.5 | 47 | 57 |
| 2004 | 53 | 24 | 0.056 | 0.067 | +0.044 | -0.014 | 1.08 | 5.7 | 50 | 22 |
| 2005 | 52 | 34 | 0.091 | 0.094 | +0.080 | -0.012 | 1.15 | 4.7 | 44 | 26 |
| 2006 | 52 | 17 | 0.118 | 0.073 | +0.084 | -0.027 | 1.21 | 5.6 | 82 | 79 |
| 2007 | 52 | 24 | 0.186 | 0.108 | +0.118 | -0.062 | 1.39 | 6.7 | 79 | 322 |
| 2008 | 52 | 40 | 0.216 | 0.066 | +0.128 | -0.090 | 1.45 | 8.8 | 82 | 80 |

What this table says: before 2009 the skew was flat at first and steepened year by year (-0.002 in 2002, +0.216 in 2008), on wing options
trading tens to hundreds of contracts where the graded years trade thousands.

Worth noticing: because SKEW kept rising, 107 of the 148 thin-year weeks placed in thirds land in the high third, so their gap (+2.17% a
week) rests on 14 low-skew weeks; it says nothing.

## The trade line (reported, not graded)

Long one lot of NIFTY futures from the reading close to the next in every high-skew week of gate 2. Every figure is after the discount broker's
charges (0.0568% of the contract value a round trip, from costs.py) and the futures carry (6.5% a year): together 0.15% a traded week on
average.

One row is one stretch of the trade line's weeks.

- stretch: which reading weeks (the halves split by reading day: 2010-01-08 to 2013, and 2014 to 2019-01-18)
- top-third weeks held: weeks long one lot of NIFTY futures
- separate holds: runs of back-to-back top-third weeks, each one entry and one exit
- rolls paid: times a held run outlived its contract and moved to the next month, one round trip each
- average a traded week after cost and carry, %: the week's index return minus the futures carry and the discount broker charges, percent of the
  contract value
- luck-wobble: that average over its luck-wobble (weeks treated as independent)
- weeks in profit, %: share of held weeks that made money after cost and carry
- worst week, %: the single worst held week
- all traded weeks added up, %: the sum of the held weeks' results, percent of one contract's value

| stretch | top-third weeks held | separate holds | rolls paid | average a traded week after cost and carry, % | luck-wobble | weeks in profit, % | worst week, % | all traded weeks added up, % |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| 2010-01-08 to 2019-01-25, all | 197 | 53 | 28 | +0.218 | +1.45 | 59 | -5.93 | +42.9 |
| half: 2010-2013 | 62 | 13 | 9 | +0.388 | +1.16 | 58 | -5.18 | +24.0 |
| half: 2014-2019 | 135 | 40 | 19 | +0.140 | +0.89 | 59 | -5.93 | +18.8 |

What this table says: the line made +0.22% a traded week after cost and carry, 1.45 luck-wobbles: inside luck.

Worth noticing: 2014-2019 held twice as many weeks as 2010-2013 and made less on each: the steepening skew of 2015-2018 put most of those
weeks in the high third.

Rupees. Percent results are applied to today's contract value: one lot of 65 units x 24,032, the mean of the index file's last 60 closes
(2026-02-17 to 2026-05-19), Rs 1,562,083. The margin is assumed at 13% of that, Rs 203,071 a lot (mclib.MARGIN_PCT, not a SPAN run).

One row is one size of the trade line on the test capital, 2010-01-08 to 2019-01-25.

- size: risk-managed = the most lots whose worst losing run stays within 20% of the test capital; all-in = the most lots the margin allows
- lots of 65: NIFTY futures lots of 65 units (today's lot)
- margin needed, Rs: the exchange margin blocked, assumed 13% of the contract value
- profit a held week, Rs: the average held week after cost and carry
- profit a month, Rs: the total after cost and carry over the 472 scored weeks, per week x 52 / 12
- worst losing run, Rs: the largest fall of the running rupee total from a high point to a later low
- worst losing run, % of capital: the same as a share of the test capital
- worst single week, Rs: the worst held week

| size | lots of 65 | margin needed, Rs | profit a held week, Rs | profit a month, Rs | worst losing run, Rs | worst losing run, % of capital | worst single week, Rs |
|:---|---:|---:|---:|---:|---:|---:|---:|
| risk-managed: no size fits, one lot is the smallest | 1 | 203,071 | +3,401 | +6,152 | -292,789 | 29 | -92,699 |
| all-in | 4 | 812,283 | +13,605 | +24,607 | -1,171,154 | 117 | -370,797 |

What this table says: at one lot the line made about Rs 6,152 a month, and its worst losing run, Rs 292,789, is 29% of capital: even one lot
breaks the 20% limit.

Worth noticing: all-in, the worst run (Rs 1,171,154) is more than the whole capital.

## Checks

- Registration: row 69's first seven cells hash to the value fixed in the script before any data was read; the script stops if they change.
- Data: NIFTY_options.csv matches the MANIFEST's MD5 (cdf712ca03780199b796fd72ee2ae30a); the cleaning reproduces its counts exactly.
  FH_SETTLE_PRICE and FH_UNDERLYING_VALUE are never read; the index comes from data/NIFTY 50_day.csv. No other option file was opened.
- Order: step zero was saved at 2026-10-02 11:30:10; the first full run, which computed the first slope, started at 2026-10-02 11:32:46
  (data/options/kaggle_amogharyan10/cache/row69_*.json). Every run re-derives step zero and stops if a figure differs.
- Weeks: 525 graded reading days (2009-01-02 to 2019-01-18), 524 valid; the three evening sessions fall back to the trading day before
  (asserted); days left run 5 to 29; 118 roll weeks. All match the design's count.
- No look-ahead in the thirds: every cut uses only earlier weeks (asserted). The first scored week was cut on 13 same-band weeks; the
  smallest pool was 12.
- Parity: at the two strikes next to the at-the-money one, the call's and the put's implied deviation on the parity forward differ by 2.0%
  of the at-the-money figure in the middle week (90th percentile 4.2%): small against a SKEW of about 17%.
- Small-sample bias of a slowly changing predictor (Stambaugh): SKEW carries over 0.69 a week, but its weekly changes are unrelated to the
  week's return (correlation -0.01), so the bias is 0.00 luck-wobbles.
- Trade line: 53 separate holds and 28 rolls; the future is the contract the reading used, so a single week never reaches its expiry. Carry
  0.125% and charges 0.023% a traded week on average.

## The three things to take away

1. On ten years no test had used for this question, NIFTY's skew did not predict next week's return: +0.12% a week per 0.10 of SKEW, 0.76
   luck-wobbles, where the bar was 2.
2. Row 65's +0.71% line sits 3.7 luck-wobbles above what 2009-2019 shows, and this test would have seen it 93-98% of the time: it was most
   likely the luck of looking, not a lasting property of NIFTY's skew.
3. Long futures in the high-skew weeks made about Rs 6,152 a month at one lot after cost and carry, inside luck (1.45), with a worst run of
   29% of capital. There is no trade here.
