Do the frozen stock rules make money on 2022-2026, data they never saw, after cost? YES. 5 of 5 pass, and the book of all five makes about
Rs 18,622 a month on the test capital at the risk-managed size, worst run Rs 56,925 (6% of capital). But the same fade made money on 123 of 165
F&O stocks, so the profit is the opening auction pattern, not a stock personality; choosing these five added a margin that only just beat
luck (a random five did as well about 2 times in 100).

What happened. On the holdout, 2022-01-01 to 2026-05-15, prices the rules never saw, the five kept Rs +140 to +270 per Rs 1 lakh a trade
after cost, 2.75 to 6.65 luck-wobbles from zero (the t-stat), all above row 23's bar of 2.6. But the same rule on all 165 stocks stage one
kept, the placebo, made money on 3 in 4 of them, the median stock Rs +96 a trade, best where trading is thinnest.

The catch. Every entry is NSE's official open, the price its 9:00 to 9:08 call auction sets. An order resting in the auction gets that
price, so the profit is not automatically fake, and it is not confined to days when the open was the day's high or low. Whether a retail
order placed on the 9:07 indicative price fills near the final price, daily data cannot show: that is row 24's log, about ten sessions at
the screen.

HDFCBANK, the owner's example, was not among the five; stage one found no personality in it. On the holdout the same fade kept Rs +89 per Rs
1 lakh a trade (t 2.32, rank 86 of 165), all of it on days the open was the day's best price for the fade: the auction print doing the work,
not the stock. HDFC Ltd, merged into it in July 2023, was last on the F&O list on 2023-07-11 and was never in the 165 (eod2 has no file for
it).

# Steps 23-25 - stock screen stage two: freeze A's five rules on the 2022-2026 holdout, the placebo on all 165 stocks, the spread and the forward ledger

Terms are explained in plain words in GLOSSARY.md (project root); the new ones are defined below at first use.

## Words used in this file

**holdout**: data the rules never saw while they were chosen; here 2022-01-01 to 2026-05-15.

**placebo**: the same rule run on stocks nobody picked. If they do as well, the picking added nothing.

**survivorship**: the trap of testing only names still around today. Here a stock stops trading on the first day NSE's per-date F&O list no
longer carries it.

**official open, auction price, indicative price**: from 9:00 to 9:08 NSE collects every order for a stock and then matches them at one
price, the official open; while orders come in it shows the price it would match at now, the indicative price.

**fade**: trade against the gap: sell after a gap up, buy after a gap down, aiming for yesterday's close.

**t-stat**: the average trade divided by its luck-wobble (its standard error); above 2 is hard to get by chance.

**Bonferroni bar**: when five rules are tested at once each must clear a higher bar, so that the chance of any one passing by luck stays
near 1 in 20; for five rules that is a t-stat above 2.6 instead of 2.

**hit-rate check (one-sided binomial)**: the chance a coin would win at least this many of the trades. Secondary here: a rule that banks a
fixed target wins often by design, so the check is easy to pass.

**worst losing run (drawdown)**: the deepest fall of the running rupee total from a high point to a later low.

**risk-managed and all-in**: the largest position whose worst losing run stays at or under 20% of the test capital; and the most the capital
carries without borrowing.

**break-even spread**: the widest bid-ask spread (the gap between the best price to buy and to sell), paid half on the way in and half on
the way out, at which the average trade still makes money after cost.

**liquidity third**: the 165 stocks cut into three groups of 55 by how much their futures traded on 2021-12-31.

**open was the best price for the fade**: the official open was the day's high after a gap up (its low after a gap down): the fade sold
(bought) at the best price of the day.

**Sharpe**: a year's profit divided by its wobble. The Sharpe law: it grows with the square root of the number of independent bets a year.

## The registered rows, printed as written

Rows 23, 24 and 25 of research/roadmap.md, amended 2026-10-01 before any holdout data was read. The copies held inside 23_stock_holdout.py
were checked against the roadmap on this run: row 23 matches the roadmap; row 24 matches the roadmap; row 25 matches the roadmap.

```
| 23 | STOCK PERSONALITY SCREEN, part 4: holdout (GATE AMENDED 2026-10-01 before any data was read) | run ONLY the frozen rules;
the script refuses to run unless results/22_frozen_rules.json's hash matches; a name stops trading on the date its futures stop,
from the per-date symbol list, with no look-ahead about which names those are | eod2_data;
data/options/fo_stock_symbols_by_date.csv for survivorship | HOLDOUT 2022-01-01 to 2026-05-15 | the rule's own instrument from
costs.py: stock futures 0.0568%, cash intraday 0.0352%; an options column with a stated spread assumption as comparison only |
net profit after cost above zero with t above 2.6, the Bonferroni bar for five rules, at least 50 trades, and positive at the
risk-managed size on the test capital; the one-sided binomial on hit rate reported as secondary. AMENDED from 'edge of 8 points',
which was borrowed from the index band tests; a realistic single-stock daily edge is 1 to 4 points and could never clear 8 | not
run | PROPOSED |

| 24 | STOCK PERSONALITY SCREEN, part 5: the spread | REDESIGNED 2026-10-01 before any holdout was read: a stock's official open
is the pre-open call-auction price, a real matched price, so the live question is not a queue race as in row 49 but whether a
fade order placed on the indicative price during 9:00 to 9:07 is filled near the final auction price and whether that price then
reverts. For each frozen name over about ten sessions log the indicative price near 9:07, the final auction price at 9:08, the
first continuous trade at 9:15, the price at 15:15 and the close, in results/stock_spread_log.csv; also give each rule's
break-even spread | row 23's results | not applicable | not applicable | the logged median spread sits below each rule's
break-even spread | not run | PROPOSED, needs the owner at the screen |

| 25 | STOCK PERSONALITY SCREEN, part 6: forward | the frozen rules on every day after 2026-05-15, refreshed by `git pull` of
eod2_data, no NSE fetch; one row per trade to a ledger, the same as the weekly straddle's | eod2_data | forward only | as row 23 |
as row 23, re-read as live trades accumulate | not run | PROPOSED |
```

## The hash, and TRAIN reproduced before 2022 was read

Before any price after 2021-12-31 was read, the script recomputed the SHA-256 of the frozen rules block exactly as 22_freeze_rules.py does:
9885fcaea640d9e5bb691340d40d9a1743c77aba62539d507c220ed5cffe061d. It matches the stored hash and the one quoted in roadmap row 22; the rules
were frozen at 2026-10-01T02:40:15+05:30. 22_freeze_rules.verify() passed, and all five rules are the gap-fill fade with the frozen
parameters.

Then, with stage one's clipped loaders, the frozen code reproduced every TRAIN number in the frozen file to the last printed digit: for the
five, the trades, winners, profit per trade, t-stat, worst run, fill rate and open-extreme share; and the TRAIN fade figure of all 165
stocks. Only then was the 2021-12-31 clip lifted.

## How the frozen rule was applied

The rule, as frozen: after a gap bigger than half the spread of the previous 20 days' gaps, sell at the official open after a gap up and buy
after a gap down; take profit at yesterday's official close if the day's range reaches it, otherwise exit at the official close; no stop;
cash intraday at 0.0352% of the position a round trip (costs.equity_round_trip at the discount broker). Every figure in this file is after that cost.

Literal readings. Gaps from late 2021 fill the 20-day window on the first holdout days, but no 2021 trade counts. A day eod2 left unadjusted
for a demerger (a one-day move beyond +100% or -50%) is trimmed, not traded: 3 days among the 165, 0 in the five. A name that leaves the F&O
list stops for good, even if it comes back.

Special Saturday sessions (2024-01-20, 2024-03-02, 2024-05-18 and the budget days 2025-02-01 and 2026-02-01) are in NIFTY's calendar and are
traded like any day: 14 of the five's 2,636 trades, 14 of them winners. Leaving them out moves a rule's profit per trade by at most Rs 2.9
per Rs 1 lakh.

What the check misses: a demerger smaller than -50% still leaves a false gap in eod2, which the fade trades at the open: NMDC 2022-10-27
(-29%), PEL 2022-08-30 (-45%), TATAMOTORS 2025-10-14 (-39%); 3 placebo trades out of 83,268, none in the five.

The exit at 'the close' uses NSE's official close, a 30-minute average of 3:00 to 3:30 PM that cannot be traded exactly; a real exit would
be near the last traded price at about 3:29 PM. The take-profit counts as filled when the range reaches yesterday's close, a little
optimistic: 0.7% to 2.6% of the five's fills only touched it.

## The placebo: the same fade on all 165 stocks (this decides the owner's question)

One row is a group of the stocks stage one kept, each trading the identical frozen rule over the holdout, with the same survivorship and
cost. The columns:

- which stocks: the group.
- stocks: how many stocks are in it.
- stocks that made money after cost: how many had a positive average trade, with the share.
- profit per trade after cost, Rs: the median stock's average trade (for the frozen five, their average), in rupees per Rs 1 lakh of position.
- the same in TRAIN, Rs: the same figure on 2010-2021, in-sample, from the frozen file.
- open was the best price for the fade: the median stock's share of trades on which the open was the day's high after a gap up or its low after a gap down, in %.
- profit per trade on the other days, Rs: the median stock's average trade on days the open was neither the day's high nor its low, per Rs 1 lakh.

| which stocks                   | stocks   | stocks that made money after cost   | profit per trade after cost, Rs   | the same in TRAIN, Rs   | open was the best price for the fade   | profit per trade on the other days, Rs   |
|:-------------------------------|:---------|:------------------------------------|:----------------------------------|:------------------------|:---------------------------------------|:-----------------------------------------|
| the frozen five                | 5        | 5 of 5 (100%)                       | +186                              | +471                    | 11%                                    | +163                                     |
| all 165 screened stocks        | 165      | 123 of 165 (75%)                    | +96                               | +263                    | 9%                                     | +86                                      |
| least traded third             | 55       | 45 of 55 (82%)                      | +112                              | +412                    | 10%                                    | +104                                     |
| middle third                   | 55       | 44 of 55 (80%)                      | +96                               | +265                    | 9%                                     | +93                                      |
| most traded third              | 55       | 34 of 55 (62%)                      | +44                               | +164                    | 8%                                     | +34                                      |
| HDFCBANK (the owner's example) | 1        | 1 of 1 (100%)                       | +89                               | +119                    | 14%                                    | -4                                       |

What this table says: the same fade made money on 123 of 165 stocks; the median stock kept Rs +96 a trade against the five's Rs +186, and
the least traded third did best (Rs +112) and the most traded worst (Rs +44), the same order as TRAIN.

Worth noticing: everything shrank from TRAIN: the median stock from Rs +263 to Rs +96 a trade, the five from Rs +471 to Rs +186.

One row is a yardstick for the frozen five's average trade. Luck's bar comes from 100,000 baskets of five stocks drawn at random from the
165: if the five's average beats 95% of them, the picking added more than luck. The columns:

- yardstick: what the five are compared with.
- profit per trade after cost, Rs: the yardstick's average trade, in rupees per Rs 1 lakh of position.
- share of baskets at or above the five (p): how often luck alone did as well as the five; below 0.05 means the five beat luck.

| yardstick                                                              | profit per trade after cost, Rs   | share of baskets at or above the five (p)   |
|:-----------------------------------------------------------------------|:----------------------------------|:--------------------------------------------|
| the frozen five, their average                                         | +186                              | -                                           |
| the median stock of the 165                                            | +96                               | -                                           |
| random five-stock baskets: the middle basket                           | +82                               | -                                           |
| random five-stock baskets: luck's bar (95th percentile)                | +164                              | 0.019                                       |
| added after the run: baskets with the five's liquidity mix, luck's bar | +182                              | 0.042                                       |

What this table says: the five beat luck's bar, Rs +186 against Rs +164 a trade (p 0.019), so picking them added something beyond a random
five, but only just: drawn to the same liquidity mix (3 from the least traded third, 2 from the middle) the bar is Rs +182 and p 0.042.

Worth noticing (added after the run): a stock's TRAIN fade profit predicts its holdout one across all 165, rank correlation 0.50 (how alike
two orderings are, -1 to +1), 0.30 to 0.56 inside each third. So the picking was not empty: how well a stock's open fades lasts.

## The five frozen rules on the holdout: the grade

One row is one frozen rule on its own stock over the holdout, after the cash intraday cost, per Rs 1 lakh of position (cash has no lot). The
columns:

- stock: the frozen stock.
- trades: holdout trades.
- trades that made money after cost: count, with the share.
- profit per trade after cost, Rs: the average trade, per Rs 1 lakh of position.
- t-stat: the average over its luck-wobble; row 23 needs above 2.6.
- total, Rs: every holdout trade added up, at Rs 1 lakh a trade.
- worst losing run, Rs: the deepest fall of that running total, trade by trade.
- hit-rate check, p (secondary): the one-sided binomial: the chance a coin wins this many.
- TRAIN, Rs: profit per trade after cost on 2010-2021, in-sample, per Rs 1 lakh.
- as a bought option, % of premium (comparison only): the same signal as an at-the-money option bought at the open: profit per trade after cost, % of the premium paid.
- passes row 23?: yes if all four parts of the gate hold.

| stock      | trades   | trades that made money after cost   | profit per trade after cost, Rs   | t-stat   | total, Rs   | worst losing run, Rs   | hit-rate check, p (secondary)   | TRAIN, Rs   | as a bought option, % of premium (comparison only)   | passes row 23?   |
|:-----------|:---------|:------------------------------------|:----------------------------------|:---------|:------------|:-----------------------|:--------------------------------|:------------|:-----------------------------------------------------|:-----------------|
| MARICO     | 505      | 413 of 505 (82%)                    | +270                              | 6.65     | +136,385    | -8,119                 | below 0.0001                    | +412        | +3.33                                                | yes              |
| DABUR      | 499      | 383 of 499 (77%)                    | +140                              | 3.36     | +69,734     | -8,930                 | below 0.0001                    | +366        | -0.03                                                | yes              |
| OBEROIRLTY | 556      | 426 of 556 (77%)                    | +157                              | 2.75     | +87,255     | -22,318                | below 0.0001                    | +538        | -1.23                                                | yes              |
| GODREJCP   | 539      | 425 of 539 (79%)                    | +170                              | 3.65     | +91,666     | -16,482                | below 0.0001                    | +355        | -1.07                                                | yes              |
| TRENT      | 537      | 435 of 537 (81%)                    | +192                              | 3.41     | +102,877    | -18,848                | below 0.0001                    | +686        | -1.05                                                | yes              |

What this table says: 5 of 5 pass; each made money after cost on about 500 trades at a t-stat above 2.6, from Rs +140 (DABUR) to Rs +270
(MARICO) per Rs 1 lakh a trade, against Rs +355 to +686 in TRAIN.

Worth noticing: bought as options the same signal loses on 4 of the five; only MARICO stays positive (+3.3% of premium, t 2.62), because a
one-day option pays a day's time decay and the assumed spread out of a small move.

MARICO. Row 23 asks for a profit after cost above zero with a t-stat above 2.6, at least 50 trades, and a positive total at the risk-managed
size. It made Rs +270 per Rs 1 lakh a trade over 505 trades, 6.65 luck-wobbles from zero, and Rs +272,771 at Rs 200,000 a trade, so it
passes.

DABUR. Row 23 asks for a profit after cost above zero with a t-stat above 2.6, at least 50 trades, and a positive total at the risk-managed
size. It made Rs +140 per Rs 1 lakh a trade over 499 trades, 3.36 luck-wobbles from zero, and Rs +139,468 at Rs 200,000 a trade, so it
passes.

OBEROIRLTY. Row 23 asks for a profit after cost above zero with a t-stat above 2.6, at least 50 trades, and a positive total at the risk-
managed size. It made Rs +157 per Rs 1 lakh a trade over 556 trades, 2.75 luck-wobbles from zero, and Rs +174,509 at Rs 200,000 a trade, so
it passes.

GODREJCP. Row 23 asks for a profit after cost above zero with a t-stat above 2.6, at least 50 trades, and a positive total at the risk-
managed size. It made Rs +170 per Rs 1 lakh a trade over 539 trades, 3.65 luck-wobbles from zero, and Rs +183,332 at Rs 200,000 a trade, so
it passes.

TRENT. Row 23 asks for a profit after cost above zero with a t-stat above 2.6, at least 50 trades, and a positive total at the risk-managed
size. It made Rs +192 per Rs 1 lakh a trade over 537 trades, 3.41 luck-wobbles from zero, and Rs +205,754 at Rs 200,000 a trade, so it
passes.

The option column is a comparison, never the grade. Single-stock option prices are not on disk and their spreads are unmeasured, so each
trade buys a modelled at-the-money option at the open (a put after a gap up, a call after a gap down): Black-Scholes on the stock's last 20
days of realised volatility, the next monthly expiry, a full day's time decay, the discount broker's charges, and an ASSUMED 3% bid-ask spread, half
paid each way.

## Split by the open: is the profit only the auction price that was never bettered?

One row is one frozen rule, or every trade of all 165 stocks pooled, split three ways by where the official open sat in the day's range. The
columns:

- which trades: a frozen stock, or all 165 stocks pooled.
- open was the best price, share: trades on which the open was the day's high after a gap up or its low after a gap down, in %.
- profit per trade on those days, Rs: per Rs 1 lakh of position, after cost.
- open was the worst price, share: trades on which the open was the day's low after a gap up or its high after a gap down, in %.
- profit per trade on those days, Rs : per Rs 1 lakh, after cost.
- all other days: profit per trade, Rs: the trades whose open was neither the day's high nor its low.
- all other days: t-stat: their average over its luck-wobble.
- share of the total profit made on the other days: in %; above 100% means the extreme days lost money net.

| which trades                       | open was the best price, share   | profit per trade on those days, Rs   | open was the worst price, share   | profit per trade on those days, Rs    | all other days: profit per trade, Rs   | all other days: t-stat   | share of the total profit made on the other days   |
|:-----------------------------------|:---------------------------------|:-------------------------------------|:----------------------------------|:--------------------------------------|:---------------------------------------|:-------------------------|:---------------------------------------------------|
| MARICO                             | 17%                              | +845                                 | 1%                                | -1,753                                | +175                                   | 3.94                     | 53%                                                |
| DABUR                              | 11%                              | +796                                 | 2%                                | -1,985                                | +102                                   | 2.41                     | 64%                                                |
| OBEROIRLTY                         | 7%                               | +992                                 | 3%                                | -2,826                                | +178                                   | 3.18                     | 102%                                               |
| GODREJCP                           | 11%                              | +942                                 | 5%                                | -2,025                                | +189                                   | 4.48                     | 94%                                                |
| TRENT                              | 10%                              | +973                                 | 2%                                | -2,930                                | +172                                   | 3.03                     | 79%                                                |
| all 165 stocks, every trade pooled | 9%                               | +918                                 | 3%                                | -2,545                                | +70                                    | 15.30                    | 84%                                                |

What this table says: the profit does not sit only on the days the auction price was never bettered; on the other days, 88% of all trades,
every frozen rule still made money, t 2.41 to 4.48. So in 2022-2026 it is not only the never-traded-again opening print stage one found in
TRAIN's early years.

Worth noticing: the best-price days won Rs 796 to 992 a trade and the worst-price days lost Rs 1,753 to 2,930; for OBEROIRLTY and GODREJCP
the two all but cancel, so their profit comes from the ordinary days, when the open was beaten later in the day but the price still came
back part of the way.

## Year by year

One row is one calendar year of the holdout (2026 runs to 15 May). The columns:

- year: the calendar year.
- the five: trades: trades of the five rules together.
- the five: profit per trade, Rs: after cost, per Rs 1 lakh of position.
- the five: t-stat: that year's average over its luck-wobble.
- the five: open was the best price: share of their trades, in %.
- all 165 pooled: profit per trade, Rs: every trade of every stock that year, after cost, per Rs 1 lakh.

| year   | the five: trades   | the five: profit per trade, Rs   | the five: t-stat   | the five: open was the best price   | all 165 pooled: profit per trade, Rs   |
|:-------|:-------------------|:---------------------------------|:-------------------|:------------------------------------|:---------------------------------------|
| 2022   | 658                | +136                             | 2.85               | 10%                                 | +38                                    |
| 2023   | 635                | +176                             | 5.37               | 10%                                 | +69                                    |
| 2024   | 609                | +184                             | 3.67               | 11%                                 | +124                                   |
| 2025   | 530                | +251                             | 5.17               | 13%                                 | +116                                   |
| 2026   | 204                | +205                             | 2.10               | 11%                                 | -65                                    |

What this table says: the five together made money after cost in 5 of 5 years, and so did the pooled 165 in 4 of 5; the profit did not fade
away inside the holdout.

Worth noticing: the pooled 165 lost in 2026 (Rs -65 a trade over 5,120 trades) while the five kept Rs +205; the broad effect is not
guaranteed every year, and four and a half months is a short stretch.

## Survivorship: who was allowed to trade, and when

One row is one fact about the per-date F&O list (data/options/fo_stock_symbols_by_date.csv) over the holdout, or what it did to the 165
names. The columns:

- what was counted: the fact.
- count: how many.
- which, or a note: examples or the rule applied.

| what was counted                                         | count             | which, or a note                                                                       |
|:---------------------------------------------------------|:------------------|:---------------------------------------------------------------------------------------|
| trading days in the holdout                              | 1,082             | NIFTY's calendar, 2022-01-03 to 2026-05-15                                             |
| days the list has rows for                               | 952 of 1082 (88%) | the others are pre-expiry days with no rows up to 2024-06-19: unknown, not absent      |
| longest run of days with no rows                         | 2                 | status carried forward from the last day with rows                                     |
| names that left the list during the holdout, and stopped | 48 of 165 (29%)   | e.g. PFIZER 2022-04-29, APLLTD 2022-07-01, NBCC 2022-07-29, GSPL 2022-11-25            |
| names that came back to the list later                   | 3                 | IBULHSGFIN, NBCC, TORNTPOWER: not restarted                                            |
| frozen names that left the list                          | 0 of 5 (0%)       | all five traded the whole holdout                                                      |
| names whose eod2 file ends inside the holdout            | 2                 | GSPL 2026-05-11, PEL 2025-09-22: both had already left the list                        |
| days trimmed by the split check                          | 3                 | SIEMENS 2025-04-07, ABFRL 2025-05-22, VEDL 2026-04-30 (demergers eod2 left unadjusted) |
| HDFC Ltd's last day on the list                          | 1                 | 2023-07-11: merged into HDFC Bank; never in the 165 (no eod2 file)                     |

What this table says: the list covers 88% of holdout days with no gap longer than 2 days; 48 of the 165 left F&O during the holdout and
stopped trading that day, and none of the frozen five did, so survivorship cannot have helped them.

Worth noticing: 16 of the 165 have an ISIN record that ends inside the holdout, mostly because a face-value split gave the same symbol a new
ISIN (e.g. BAJAJFINSV, BAJFINANCE, CANBK). So each name is matched by its symbol history with the latest symbol kept valid, and renames such
as MOTHERSUMI to MOTHERSON are followed too.

## What the test capital can carry

One row is a position size on the test capital for the five rules run together. Risk-managed is the largest equal position per name whose worst
losing run stays at or under 20% of capital; all-in is Rs 2 lakh a name, the capital spread over five names without borrowing. The columns:

- size: risk-managed or all-in.
- position per name, Rs: rupees in each trade.
- names carried at once: how many of the five fit at once without leverage.
- profit per month, Rs: the holdout average, after cost.
- worst losing run, Rs: the book's deepest fall, day by day.
- worst losing run, % of capital: that fall over the test capital.
- worst single day, Rs: the book's worst day.

| size         | position per name, Rs   | names carried at once   | profit per month, Rs   | worst losing run, Rs   | worst losing run, % of capital   | worst single day, Rs   |
|:-------------|:------------------------|:------------------------|:-----------------------|:-----------------------|:---------------------------------|:-----------------------|
| risk-managed | 200,000                 | 5                       | +18,622                | -56,925                | 5.7                              | -24,021                |
| all-in       | 200,000                 | 5                       | +18,622                | -56,925                | 5.7                              | -24,021                |

What this table says: at Rs 200,000 a name the book made about Rs 18,622 a month and its worst run cost Rs 56,925, 6% of capital; the cash,
not the 20% limit, sets the size, so the two rows are the same.

Worth noticing: the 20% limit alone would allow about Rs 7.0 lakh a name, which only intraday leverage could fund; nothing here assumes
leverage. On 5 names at once, the most the holdout ever had open on one day, the test capital is fully used.

## The Sharpe law: what the bets a year promised

One row is one input or output of the Sharpe law for the five rules together. The columns:

- what: the quantity.
- TRAIN 2010-2021, stage one (in-sample): from the frozen file.
- holdout 2022-2026: the same, computed the same way on the holdout.

| what                                                 | TRAIN 2010-2021, stage one (in-sample)   | holdout 2022-2026   |
|:-----------------------------------------------------|:-----------------------------------------|:--------------------|
| bets a year, the five together                       | 688                                      | 604                 |
| profit per bet after cost, %                         | 0.472                                    | 0.185               |
| wobble per bet (standard deviation), %               | 1.507                                    | 1.136               |
| Sharpe the law promises if the bets were independent | 8.22                                     | 4.01                |
| Sharpe of the equal-weight book, realised            | 7.06                                     | 3.59                |
| betting days on which two or more of the five bet    | 87%                                      | 79%                 |

What this table says: the holdout kept most of the bets (604 a year against 688) but the profit per bet fell from 0.47% to 0.19%, so the
book's realised Sharpe fell from 7.06 to 3.59, still high, and earned on the opening print.

Worth noticing: the bets still bunch on the same days, so the law's independent-bets figure (4.01) overstates the book (3.59), as it did in
TRAIN.

## What 'open' and 'close' mean, and when (web-sourced: validate before forwarding)

One row is a period, with which stocks NSE's opening call auction covered and what the official open was. The dates come from the web pages
named, not from NSE's archives. The columns:

- period: the dates.
- stocks the opening auction covers: which stocks had a pre-open call auction.
- NSE's official open: what the open price is in that period.
- source (web): the page the fact was read from.

| period                                                                         | stocks the opening auction covers                        | NSE's official open                                                                                                                                | source (web)   |
|:-------------------------------------------------------------------------------|:---------------------------------------------------------|:---------------------------------------------------------------------------------------------------------------------------------------------------|:---------------|
| before 18 Oct 2010                                                             | none                                                     | the first trade of the day                                                                                                                         | [1]            |
| 18 Oct 2010 to 31 Mar 2013                                                     | Nifty 50 and Sensex stocks (SEBI CIR/MRD/DP/21/2010)     | the auction price for those; the first trade for every other stock                                                                                 | [1], [2]       |
| 1 Apr 2013 to 6 Sep 2026: all of TRAIN after March 2013 and all of the holdout | all stocks not classed illiquid (SEBI CIR/MRD/DP/6/2013) | the auction's equilibrium price (orders 9:00 to 9:08, closing at a random moment in the 8th minute); the first trade if the auction finds no price | [2], [3], [4]  |
| from 7 Sep 2026 (forward period only)                                          | the same                                                 | the auction price, with order entry now closing at random between 9:08 and 9:10 and a limit-orders-only last phase                                 | [5], [6]       |

What this table says: every holdout day falls in the third row, so the open means the same thing throughout 2022-2026. In TRAIN it did not:
for a stock outside the Nifty 50 and Sensex the open before April 2013 was its first trade; this report does not check which of the five
were index members then.

Worth noticing: from 3 August 2026 NSE sets the official close of F&O stocks in a closing auction (orders 3:20 to 3:30 PM; continuous
trading in them ends at 3:15 PM), so the close used throughout the holdout, a 30-minute average, is gone [5], [7]. The discount broker's page also
moves its automatic square-off of equity intraday positions to 3:00 PM [5], so a live intraday trade could no longer simply be held to the
close.

Sources, all web pages read on 2026-10-02 (web-sourced: validate before forwarding):

1. IUP Journal of Applied Finance, January 2016, on the 18 October 2010 start: https://www.iupindia.in/1601/Applied%20Finance/The_Pre-Open_Call_Auction.html
2. SEBI circular CIR/MRD/DP/6/2013 of 14 February 2013, via taxguru: https://taxguru.in/sebi/introduction-periodic-call-auction-illiquid-scrips-extension-preopen-session-scrips.html
3. 5paisa, NSE pre-open market page (open price rules): https://www.5paisa.com/nse-pre-open-market
4. NSE, pre-open session page (seen only in search results; it did not load): https://www.nseindia.com/static/products-services/equity-market-pre-open
5. The discount broker Kosh, 14 July 2026, closing auction and RMS changes: the broker's published charges page
6. Zerodha Trading Q&A, January 2026, pre-open changes from 7 September 2026: https://tradingqna.com/t/sebi-introduces-closing-auction-session-cas-for-f-o-stocks-and-revises-pre-open-session/190558
7. NiftyTrader, 3 August 2026, closing auction goes live: https://www.niftytrader.in/markets/new-fo-closing-auction-rules-india-2026/

## Row 24: the break-even spread, and the spread log

One row is one frozen rule. The break-even spread is the widest bid-ask spread, paid half on the way in and half on the way out, that still
leaves the average trade above zero after cost. The columns:

- stock: the frozen stock.
- break-even spread, % of the price: equal to the profit per trade after cost, in %.
- official close on 2026-05-15, Rs: the holdout's last price, to turn the % into rupees.
- break-even spread, Rs per share: the % times that price.

| stock      | break-even spread, % of the price   | official close on 2026-05-15, Rs   | break-even spread, Rs per share   |
|:-----------|:------------------------------------|:-----------------------------------|:----------------------------------|
| MARICO     | 0.270                               | 841.15                             | 2.27                              |
| DABUR      | 0.140                               | 467.70                             | 0.65                              |
| OBEROIRLTY | 0.157                               | 1,617.20                           | 2.54                              |
| GODREJCP   | 0.170                               | 1,039.20                           | 1.77                              |
| TRENT      | 0.192                               | 2,734.20                           | 5.24                              |

What this table says: the widest spread each rule can absorb is 0.14% (DABUR) to 0.27% (MARICO) of the price, Rs 0.65 to Rs 5.24 a share at
15 May 2026 prices.

How to fill in results/stock_spread_log.csv. On each of about ten trading mornings, open each of the five stocks' quote or market-depth
screen in the broker's app between 9:00 and 9:08, where the auction's indicative price shows while orders are collected, and note it at
about 9:07. Then add the official open once it prints, the 9:15 first trade, the 3:15 PM price and the official close, one row per stock per
day. In note, put any real order you placed in the auction (type, price, fill) and anything odd.

Where the price shows (web-sourced): Zerodha's Kite data carries it in the quote's open field during the pre-open [8]; check where
The discount broker's app shows it on the first morning; NSE's website lists it on its pre-open market page [9].

8. Kite Connect developer forum, September 2019: https://kite.trade/forum/discussion/6462/
9. NSE pre-open market data page (seen in search results): https://www.nseindia.com/market-data/pre-open-market-cm-and-emerge-market

How it is read (this report's reading of row 24's 'spread'). For each row the logged spread is the gap between the 9:07 indicative price and
the official open, in % of the open; row 24 passes for a rule if the median over the sessions sits below that rule's break-even spread.
Whether the price then came back is read from the 9:15, 3:15 PM and closing prices against yesterday's close.

Since 7 September 2026 the auction's order entry closes at a random moment between 9:08 and 9:10 [5], [6], so the 9:07 reading still falls
inside order entry and the official open prints a minute or two later; the column names stay as registered.

<!-- forward-ledger:start -->
## Row 25: the forward ledger, every trading day after 2026-05-15 (eod2 data to 2026-12-04)

What this is. 25_stock_forward.py runs the five frozen rules on every trading day after the holdout, on eod2's copy from GitHub (no NSE
fetch), and writes one row per trade to results/stock_forward_ledger.csv: the date in and out, the instrument, the direction, the entry and
exit prices and the profit after cost in rupees. It checks the frozen hash before it reads a price, and a stored row is never changed.

Size. Each trade is Rs 2 lakh of the stock in whole shares (the test capital over the five names, no leverage), after the cash intraday cost from
costs.py. 311 trades are in the ledger, from 2026-05-18 to 2026-12-04; 93 of them were traded on or after 2026-10-01, the freeze day. All of
them are out of sample: the rules saw nothing after 2021.

Survivorship. The per-date F&O list ends on 2026-09-30 and a git pull of eod2 does not extend it, so later days carry its last known status
forward, as the rule says, until that file is extended.

One row is a group of forward trades at Rs 2 lakh a trade, after cost. The columns:

- which trades: all five rules together, or one stock.
- trades: how many forward trades.
- trades that made money after cost: count, out of the trades, with the share in brackets.
- profit per trade after cost, Rs: the average trade, in rupees.
- t-stat: the average divided by its luck-wobble; above 2 is hard to get by chance.
- total, Rs: all the forward trades added up, in rupees.
- worst losing run, Rs: the deepest fall of the running total from a high to a later low, trade by trade.

| which trades      | trades   | trades that made money after cost   | profit per trade after cost, Rs   | t-stat   | total, Rs   | worst losing run, Rs   |
|:------------------|:---------|:------------------------------------|:----------------------------------|:---------|:------------|:-----------------------|
| all five together | 311      | 218 of 311 (70%)                    | -63                               | -0.44    | -19,439     | -85,542                |
| MARICO            | 66       | 46 of 66 (70%)                      | +11                               | 0.04     | +751        | -26,086                |
| DABUR             | 68       | 41 of 68 (60%)                      | -693                              | -2.05    | -47,156     | -53,764                |
| OBEROIRLTY        | 74       | 58 of 74 (78%)                      | +304                              | 1.09     | +22,498     | -10,049                |
| GODREJCP          | 61       | 42 of 61 (69%)                      | +91                               | 0.34     | +5,555      | -18,623                |
| TRENT             | 42       | 31 of 42 (74%)                      | -26                               | -0.06    | -1,087      | -15,269                |

What this table says: the 311 forward trades so far total Rs -19,439 at Rs 2 lakh a trade, Rs -63 a trade at t -0.44; a few months of trades
is a reading, not a grade.

Worth noticing: from 3 August 2026 the official close of F&O stocks is set in a closing auction (orders 3:20 to 3:30 PM), not by the
30-minute average, and the discount broker's page moves its automatic square-off of equity intraday positions to 3:00 PM, so a live trade could no
longer be held to the close. The ledger keeps the frozen exit at the official close. Both facts are web-sourced; see the section on what the
open and close mean.

The command. Run it once a week, any evening after eod2_data has updated on GitHub: .venv/bin/python 25_stock_forward.py --pull --save . It
pulls eod2 from GitHub, adds the new trades, leaves every stored row alone and rewrites only this section. Running it twice changes nothing.

<!-- forward-ledger:end -->

## The three things to take away

1. YES on paper: 5 of 5 frozen rules pass row 23 on 2022-2026, from Rs +140 to Rs +270 per Rs 1 lakh a trade after cost at t 2.75 to 6.65,
and the book of all five makes about Rs 18,622 a month on the test capital at Rs 200,000 a name, worst run Rs 56,925 (6% of capital).

2. But it is the open, not the stock: the same fade made money on 123 of 165 F&O stocks, the median stock Rs +96 a trade, best where trading
is thin, and not only on days the auction price was never bettered. Picking these five added a margin that only just beat luck (p 0.02; 0.04
matched on liquidity); HDFCBANK, the owner's example, did about what the median stock did.

3. Every figure is a paper fill at NSE's opening auction price. The next test is the owner's: about ten sessions of
results/stock_spread_log.csv, to see whether an order placed on the 9:07 indicative price fills near the auction price. Meanwhile the
forward ledger keeps score: .venv/bin/python 25_stock_forward.py --pull --save, once a week.
