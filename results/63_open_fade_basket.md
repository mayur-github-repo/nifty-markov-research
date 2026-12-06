Does a basket of the strongest opening-gap faders make money after cost on months no test had read? NO.

At the risk-managed Rs 63,000 a trade it lost about Rs 16,129 a month on the test capital; forward worst losing run Rs 101,713 (10% of capital).

What happened. The frozen fade, trading against the opening gap, was run on the strongest faders of 2010-2021: the top third of the 165
screened stocks, frozen five left out, 51 stocks, 26 of them still on NSE's F&O list on 18 May 2026. From then to 25 Sep 2026, months no
test had read, they lost Rs 87 per Rs 1 lakh a trade after cost over 1,273 trades, 1.61 luck-wobbles below zero (the t-stat: the result over
what chance alone moves it) on daily totals. The gate fails.

The controls lost too: Rs -17 a trade for the bottom third and Rs -30 for all 160 non-frozen stocks, so the top third did not beat the
bottom third. On 2022-2026, read by row 23's placebo (the same rule on stocks nobody picked) and so in-sample, flattering, here, the basket
made Rs +76 a trade and the bottom third Rs -46; that order did not carry forward.

The catch. Every entry is a paper fill at NSE's opening auction price, and every trade that missed its target exits at the official close,
which a discount broker intraday position can no longer reach (web, unverified: it is squared off at 3:00 PM). These are reasons a live copy could
differ, not reasons to expect better: on paper the basket loses even with no bid-ask spread at all.

# Step 63 - the open-fade basket: the frozen gap fade on the strongest faders, graded on the forward months

Terms are explained in plain words in GLOSSARY.md (project root); the new ones are defined below at first use.

## Words used in this file

**fade**: trade against the opening gap: sell after a gap up, buy after a gap down, aiming for yesterday's close.

**official open, auction price, indicative price**: from 9:00 to about 9:08 NSE collects every order for a stock and matches them at one
price, the official open; while orders come in it shows the price it would match at now, the indicative price.

**TRAIN, in-sample**: data already looked at when a choice was made, so its figures flatter. The basket was chosen on 2010-2021 (TRAIN), and
2022-2026 was read by row 23's placebo, so it is in-sample here too.

**forward months**: the trading days after 2026-05-15, which no test had read for these stocks; only they decide.

**placebo**: the same rule run on stocks nobody picked. Row 23 ran it on all 165 screened stocks.

**top third, bottom third**: the 165 screened stocks ranked by their 2010-2021 fade profit per trade and cut into three groups of 55. The
basket is the top third without the frozen five.

**survivorship**: testing only names still around today flatters a test. Here a stock stops trading on the first day NSE's per-date F&O list
no longer carries it, as in row 23.

**median**: the middle value when the figures are sorted.

**luck-wobble (t-stat)**: how many times bigger the result is than the amount chance alone moves it; above 2 is hard to get by luck, and a
minus sign means a loss.

**daily book returns**: each day's trades added up first, then the luck-wobble is taken over days. Trades on one day move together, so
treating them as separate bets (trade by trade) flatters any result.

**break-even spread**: the widest bid-ask spread (the gap between the best price to buy and to sell), paid half on the way in and half on
the way out, at which the average trade still makes money after cost.

**worst losing run (drawdown)**: the deepest fall of the running rupee total from a high point to a later low.

**risk-managed and all-in**: the largest equal rupees a trade whose worst losing run on record stays at or under 20% of the test capital; and the
largest whose day's total stays within 5 times capital, Rs 50 lakh, the intraday margin.

**rank correlation**: how alike two orderings of the same stocks are, from -1 (opposite) to +1 (the same order).

## The registered row, printed as written

Row 63 of research/roadmap.md, registered 2026-10-02 before any forward day of these stocks was read. The copy held in
63_open_fade_basket.py was checked against the roadmap on this run: it matches the roadmap.

```
| 63 | THE OPEN-FADE BASKET (registered 2026-10-02 from row 23's placebo, before any day after 2026-05-15 was read for any stock
but the frozen five) | the frozen gap-fade rule unchanged (row 22's table: when today's gap is larger than half the spread of
the last 20 gaps, fade it at the official open, take profit at yesterday's close, else exit at the official close), traded on
the third of stage one's 165 stocks with the highest TRAIN (2010-2021) fade profit per trade, from row 23's placebo TRAIN
column, the frozen five left out; survivorship from the per-date F&O list; equal rupees a trade, total open exposure up to 5
times capital (intraday margin); controls beside it: the bottom third and all 160 | eod2 daily prices, 2026-05-18 to the last
day on disk; the frozen five's forward trades (row 25) are the only trades read in those months, so they are excluded | the
forward months decide; the 2022-2026 holdout is spent for this purpose and is shown as in-sample | cash intraday from costs.py
plus a 0.05% spread, with the break-even spread | the basket makes money after cost with t above 2, the luck-wobble computed on
DAILY book returns since trades on one day move together, at least 200 trades; and the top third beats the bottom third
(secondary) | not run | PROPOSED |
```

How it was read. The cost is costs.equity_round_trip(value, delivery=False) at the discount broker, 0.0352% of the value a round trip, plus the
registered 0.05% spread, so 0.0852% in all; every figure below is after it. The trades are row 23's own code, unchanged; nothing in the rule
was changed after the data was seen.

## First, the tie-out with rows 23 and 25

Before any forward day of the basket was read, the script checked the frozen hash as 23_stock_holdout.py does (9885fcaea640d9e5...),
reproduced the frozen TRAIN numbers of all 165 stocks to the last digit, and rebuilt row 23's placebo with row 23's code at row 23's cost
(no spread). One row is one figure printed in results/23_stock_holdout.md. The columns:

- figure: the figure as row 23's report gives it; rupees are per Rs 1 lakh a trade, after row 23's cost.
- row 23's report: the printed figure.
- this run: the same figure recomputed here.
- same?: yes if the two agree to the printed digit.

| figure                                                                     | row 23's report   | this run          | same?   |
|:---------------------------------------------------------------------------|:------------------|:------------------|:--------|
| placebo: stocks that made money after cost                                 | 123 of 165        | 123 of 165        | yes     |
| placebo: the median stock, Rs a trade per Rs 1 lakh                        | +96               | +96               | yes     |
| placebo: the median stock in TRAIN, Rs                                     | +263              | +263              | yes     |
| placebo: least traded third, median stock, Rs                              | +112              | +112              | yes     |
| placebo: middle third, median stock, Rs                                    | +96               | +96               | yes     |
| placebo: most traded third, median stock, Rs                               | +44               | +44               | yes     |
| placebo: the frozen five, their average, Rs                                | +186              | +186              | yes     |
| placebo: luck's bar from random five-stock baskets, Rs (p)                 | +164 (0.019)      | +164 (0.019)      | yes     |
| placebo: TRAIN fade profit against 2022-2026 fade profit, rank correlation | 0.50              | 0.50              | yes     |
| grade: MARICO, trades / Rs a trade / luck-wobble                           | 505 / +270 / 6.65 | 505 / +270 / 6.65 | yes     |
| grade: DABUR, trades / Rs a trade / luck-wobble                            | 499 / +140 / 3.36 | 499 / +140 / 3.36 | yes     |
| grade: OBEROIRLTY, trades / Rs a trade / luck-wobble                       | 556 / +157 / 2.75 | 556 / +157 / 2.75 | yes     |
| grade: GODREJCP, trades / Rs a trade / luck-wobble                         | 539 / +170 / 3.65 | 539 / +170 / 3.65 | yes     |
| grade: TRENT, trades / Rs a trade / luck-wobble                            | 537 / +192 / 3.41 | 537 / +192 / 3.41 | yes     |

What this table says: all 14 figures come back exactly, so the engine below is row 23's. This table alone is at row 23's cost, to match its
printed figures; every other figure in this file includes the 0.05% spread.

Worth noticing: the forward engine was checked the same way on the frozen five. It gives back all 211 trades of row 25's ledger (2026-05-18
to 2026-09-25) on the same days and sides, within whole-share rounding. The five are then left out of every group below.

## The basket, and who was allowed to trade

The ranking put four of the frozen five in the top third (TRENT 7th, OBEROIRLTY 25th, MARICO 43rd, DABUR 53rd), so the basket is the other
51; nothing was moved up to replace them, and GODREJCP, 57th, sits in the middle third. One row is a group of the 51 by what NSE's per-date
F&O list allowed. The columns:

- group: what the list did.
- stocks: how many.
- from the least traded third: how many are among the 55 stocks whose futures traded least on 2021-12-31.
- which: the stocks, best 2010-2021 fader first.

| group                                    | stocks   | from the least traded third   | which                                                                                                                                                                                                                                                |
|:-----------------------------------------|:---------|:------------------------------|:-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| allowed to trade from 18 May 2026        | 26       | 9                             | ASTRAL, CHOLAFIN, SHREECEM, NAUKRI, PIIND, CONCOR, PAGEIND, TORNTPHARM, PERSISTENT, GMRINFRA, MFSL, OFSS, CADILAHC, ASHOKLEY, TVSMOTOR, INDHOTEL, BEL, NESTLEIND, GODREJPROP, COFORGE, INDUSTOWER, MPHASIS, BRITANNIA, CUMMINSIND, COLPAL, EICHERMOT |
| left the F&O list in 2022-2023           | 6        | 6                             | HONAUT, PFIZER, WHIRLPOOL, APLLTD, RAIN, GSPL                                                                                                                                                                                                        |
| left the F&O list in 2025                | 18       | 12                            | JKCEMENT, BALKRISIND, ABBOTINDIA, RAMCOCEM, DEEPAKNTR, ABFRL, CUB, ATUL, COROMANDEL, NAVINFLUOR, IPCALAB, AARTIIND, PVR, TATACOMM, CANFINHOME, UBL, GUJGASLTD, PEL                                                                                   |
| left the F&O list in 2026, before 18 May | 1        | 1                             | SYNGENE                                                                                                                                                                                                                                              |

What this table says: only 26 of the 51 could trade in the forward months; the 25 that had left F&O, 10 of them on 28 Feb 2025, were mostly
the thin stocks that faded best in 2010-2021.

Worth noticing: the rule trades cash intraday, which needs no F&O status, but row 63 registered the F&O list as its survivorship rule, so it
is followed; the forward results of the dropped stocks were not looked at.

The list has rows for 92 of the 92 forward trading days and runs to 2026-09-30, past the last price on disk (2026-09-25), so no status had
to be carried forward. Each stretch is read on its own, as rows 23 and 25 do: NBCC and IBULHSGFIN (bottom third) left the list in 2022-2026,
came back, and trade in the forward months.

## The grade: the basket against its controls

One row is a group of stocks running the frozen rule over one stretch, after the cash intraday cost and the 0.05% spread, per Rs 1 lakh a
trade. The columns:

- which stocks: the group; the basket is the top third without the frozen five.
- stretch: the forward months, which decide, or 2022-2026, in-sample here.
- stocks that traded: allowed by the F&O list and traded at least once.
- stocks that made money after cost: of those, how many had a positive average trade.
- trades: how many trades.
- profit per trade after cost, Rs: the average trade, in rupees per Rs 1 lakh of position.
- luck-wobble, daily book (the gate): each day's trades added up, then the wobble over the stretch's trading days (92 forward, 1,082 in 2022-2026).
- luck-wobble, trade by trade (flattering): the same, counting every trade as a separate bet.
- break-even spread, % of the price: the widest bid-ask spread the average trade could pay and still break even after costs.py's charge.

| which stocks                      | stretch                  | stocks that traded   | stocks that made money after cost   | trades   | profit per trade after cost, Rs   | luck-wobble, daily book (the gate)   | luck-wobble, trade by trade (flattering)   | break-even spread, % of the price   |
|:----------------------------------|:-------------------------|:---------------------|:------------------------------------|:---------|:----------------------------------|:-------------------------------------|:-------------------------------------------|:------------------------------------|
| the basket (top third, 51 stocks) | forward months (decides) | 26                   | 9 of 26 (35%)                       | 1,273    | -87                               | -1.61                                | -2.26                                      | none: loses with no spread          |
| the bottom third (55)             | forward months (decides) | 50                   | 24 of 50 (48%)                      | 2,373    | -17                               | -0.42                                | -0.74                                      | 0.033                               |
| all 160 non-frozen stocks         | forward months (decides) | 114                  | 54 of 114 (47%)                     | 5,442    | -30                               | -0.79                                | -1.85                                      | 0.020                               |
| the basket (top third, 51 stocks) | 2022-2026 (IN-SAMPLE)    | 51                   | 40 of 51 (78%)                      | 23,610   | +76                               | 4.18                                 | 8.87                                       | 0.126                               |
| the bottom third (55)             | 2022-2026 (IN-SAMPLE)    | 55                   | 16 of 55 (29%)                      | 30,064   | -46                               | -2.21                                | -5.85                                      | 0.004                               |
| all 160 non-frozen stocks         | 2022-2026 (IN-SAMPLE)    | 160                  | 92 of 160 (57%)                     | 80,632   | +20                               | 1.12                                 | 4.27                                       | 0.070                               |

What this table says: in the forward months every group lost money after cost and the basket lost the most; in 2022-2026 the order was the
other way round, basket first and bottom third last.

Worth noticing: trade by trade, every figure looks surer than it is, in both directions: -2.26 against -1.61 for the forward basket, 8.87
against 4.18 for 2022-2026. That is why the gate reads the daily book.

Gate 1 asked whether the basket made money after cost in the forward months by more than luck would explain, with the luck-wobble taken on
daily book returns and at least 200 trades. It lost Rs 87 per Rs 1 lakh a trade across 1,273 trades, 1.61 luck-wobbles below zero, so it
fails.

Gate 2, the secondary, asked whether the top third beat the bottom third. The basket's Rs -87 a trade is worse than the bottom third's Rs
-17, so it fails. Day by day the gap is Rs -70 a trade, 1.40 luck-wobbles from zero: it could be luck, but it points the wrong way.

Did the 2010-2021 ranking still sort the stocks? Across the 114 stocks that traded in the forward months, the rank correlation between a
stock's TRAIN fade profit and its forward one was -0.12, against +0.49 on 2022-2026 for the same 160: in the forward months it sorted
nothing.

The frozen five, left out of every group here, made Rs +81 a trade at the same cost over the same months (row 25's 211 trades, 0.96 luck-
wobbles on daily returns): better than the basket, but not beyond luck.

## Year by year, then month by month

One row is a calendar year of 2022-2026 (in-sample) or a calendar month of the forward months, after cost, per Rs 1 lakh a trade. The
columns:

- period: the year or month; 2026's in-sample part ends 15 May, and the forward months run from 18 May to 25 Sep, the last day on disk.
- stretch: in-sample or forward.
- trading days: days NSE traded in the period.
- basket: trades: how many trades the basket made.
- basket: profit per trade after cost, Rs: the basket's average trade.
- basket: luck-wobble, daily book: that period alone.
- bottom third: profit per trade after cost, Rs: the bottom third's average trade.
- all 160: profit per trade after cost, Rs: every non-frozen stock's trades pooled.

| period          | stretch   | trading days   | basket: trades   | basket: profit per trade after cost, Rs   | basket: luck-wobble, daily book   | bottom third: profit per trade after cost, Rs   | all 160: profit per trade after cost, Rs   |
|:----------------|:----------|:---------------|:-----------------|:------------------------------------------|:----------------------------------|:------------------------------------------------|:-------------------------------------------|
| 2022            | in-sample | 248            | 6,716            | +58                                       | 1.34                              | -85                                             | -14                                        |
| 2023            | in-sample | 246            | 6,067            | +69                                       | 3.45                              | -54                                             | +15                                        |
| 2024            | in-sample | 249            | 5,849            | +113                                      | 4.08                              | +6                                              | +72                                        |
| 2025            | in-sample | 249            | 3,795            | +102                                      | 1.87                              | +5                                              | +61                                        |
| 2026, to 15 May | in-sample | 90             | 1,183            | -57                                       | -0.58                             | -189                                            | -126                                       |
| 18-29 May 2026  | forward   | 9              | 130              | +64                                       | 0.33                              | +167                                            | +160                                       |
| Jun 2026        | forward   | 21             | 293              | +67                                       | 0.56                              | +36                                             | +17                                        |
| Jul 2026        | forward   | 23             | 338              | -278                                      | -2.43                             | -68                                             | -116                                       |
| Aug 2026        | forward   | 21             | 244              | -150                                      | -1.24                             | -83                                             | -80                                        |
| 1-25 Sep 2026   | forward   | 18             | 268              | -30                                       | -0.40                             | -44                                             | -23                                        |

What this table says: the basket made money in 4 of 4 full years from 2022 to 2025, then lost money in 2026's first four and a half months,
before the forward months began; in the forward months only 18-29 May 2026 and Jun 2026 were positive, and Jul 2026 was the worst.

Worth noticing: the bottom third and all 160 lost in 2026's in-sample months too (Rs -189 and Rs -126 a trade), so the turn is market-wide,
not the basket's alone.

## What the test capital can carry

One row is a position size on the test capital for the basket over the forward months. All-in spreads Rs 50 lakh, 5 times capital, the intraday
margin, over the 26 basket stocks allowed on 18 May 2026; a stock trades at most once a day, so the cap is never passed. Risk-managed is the
largest equal amount whose worst losing run on the whole record, 2022 to Sep 2026, stays at or under Rs 2 lakh, 20% of capital. The columns:

- size: risk-managed or all-in.
- rupees a trade: the same for every trade.
- most trades open on one day: the busiest forward day, and the rupees open that day.
- profit per month, Rs: the forward total after cost over 4.3 months (92 trading days, 18 May to 25 Sep).
- worst losing run in the forward months, Rs: the book's deepest fall there, day by day.
- worst losing run on the whole record, Rs: the same over 2022 to Sep 2026 at this size.
- worst single day, Rs: the book's worst forward day.

| size         | rupees a trade   | most trades open on one day   | profit per month, Rs   | worst losing run in the forward months, Rs   | worst losing run on the whole record, Rs   | worst single day, Rs   |
|:-------------|:-----------------|:------------------------------|:-----------------------|:---------------------------------------------|:-------------------------------------------|:-----------------------|
| risk-managed | 63,000           | 25 (Rs 1,575,000)             | -16,129                | -101,713                                     | -197,603                                   | -15,404                |
| all-in       | 192,000          | 25 (Rs 4,800,000)             | -49,157                | -309,984                                     | -602,219                                   | -46,947                |

What this table says: at Rs 63,000 a trade the basket lost about Rs 16,129 a month over the forward months, and its worst run there cost Rs
101,713, 10% of capital; all-in at Rs 192,000 scales both by 3.0.

Worth noticing: the worst run on record began on 2 Mar 2026, inside the in-sample stretch, and was still running on 22 Sep 2026; it is what
holds the risk-managed size to Rs 63,000 a trade.

2022-2026 is not sized: the forward all-in amount would pass the Rs 50 lakh cap on its busy days, when up to 51 basket stocks traded at
once, and a second pair of sizes would be a ladder. At the risk-managed size SHREECEM (2 shares at Rs 24,800 on 18 May) and PAGEIND (1 share
at Rs 36,640 on 18 May) buy few whole shares; the figures assume the exact rupee amount.

## What the paper fill and the 3:00 PM square-off mean

Every entry here is a paper fill at the official open, the auction price. Whether a retail order placed on the 9:07 indicative price fills
near it is row 24's live log, which needs the owner at the screen; daily prices cannot answer it.

One row is a slice of the basket's forward trades, by how the trade ended or by the dates NSE changed its open and close (web-sourced
dates). The columns:

- slice: which trades.
- trading days: days in the slice.
- trades: how many.
- share of the forward trades: in %.
- profit per trade after cost, Rs: per Rs 1 lakh of position.
- luck-wobble, daily book: each day's trades in the slice added up, over the slice's days.

| slice                                                  | trading days   | trades   | share of the forward trades   | profit per trade after cost, Rs   | luck-wobble, daily book   |
|:-------------------------------------------------------|:---------------|:---------|:------------------------------|:----------------------------------|:--------------------------|
| exit: take-profit at yesterday's close                 | 92             | 800      | 63%                           | +609                              | 16.99                     |
| exit: held to the official close                       | 92             | 473      | 37%                           | -1,266                            | -9.70                     |
| dates: 18 May to 31 Jul (old open, old close)          | 53             | 761      | 60%                           | -87                               | -1.11                     |
| dates: 3 Aug to 4 Sep (closing auction sets the close) | 25             | 306      | 24%                           | -124                              | -1.21                     |
| dates: 7 Sep to 25 Sep (new pre-open as well)          | 14             | 206      | 16%                           | -34                               | -0.39                     |

What this table says: trades that reached yesterday's close won Rs +609 each and the 37% held to the official close made Rs -1,266 each; the
basket lost in 3 of the 3 date slices, so the loss does not start with the new open or close.

Worth noticing: the two exit rows sort trades by how they ended, and a trade that reached its target wins by construction, so their large
luck-wobbles only say the split is sharp, not that anything could be known in advance.

Found on the web by row 23, unverified: since 7 Sep 2026 pre-open order entry closes at a random moment between 9:08 and 9:10, and the discount broker
squares off cash intraday positions at 3:00 PM, so the frozen exit at the official close cannot be held in an intraday position.

What that means here: 37% of the forward trades were held to the close. A live copy would have closed them about half an hour earlier, at a
price daily data does not show, and a target first touched after 3:00 PM would be missed. The rule is not changed, so this is a paper
result.

For the basket's average trade to reach zero, each trade held to the close would have had to do about 0.23% of its value better at 3:00 PM
than at the official close; nothing on disk says it would, and a target missed after 3:00 PM would only add held trades.

## The three things to take away

1. NO: on the forward months, 18 May to 25 Sep 2026, the basket of the strongest 2010-2021 faders still on the F&O list (26 of 51) lost Rs
87 per Rs 1 lakh a trade after cost over 1,273 trades, 1.61 luck-wobbles below zero on daily returns, and lost even before the 0.05% spread;
at the risk-managed Rs 63,000 a trade that is about Rs -16,129 a month on the test capital.

2. The many bets did not hold together: the ranking that sorted 2022-2026 (basket Rs +76, bottom third Rs -46, in-sample) sorted nothing in
the forward months (basket Rs -87, bottom third Rs -17, all 160 Rs -30), and the fade was already losing across the board in early 2026.

3. So, on paper, the opening-auction fade is not a tradeable many-bets strategy on these months. The open threads are the frozen five's
ledger (row 25: Rs +81 a trade at this cost, not beyond luck) and the owner's spread log (row 24); a new basket would need a new
registration and months nobody has read.
