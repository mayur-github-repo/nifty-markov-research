Under the corrected gap-fill test, which F&O stocks show a personality in 2010-2021? 9 of 165 clear luck's bar. Freeze B: MARICO, DABUR, GODREJCP, OBEROIRLTY, TRENT, all with the gap-fill fade at the open, cash intraday.

Freeze C: CHOLAFIN, BALKRISIND, TATAPOWER, JKCEMENT, RAIN, all with one rule: at the close go the way of today's residual gap, exit at the next open, stock futures, unhedged (NIFTY-hedged shown beside).

Freeze B. A stock has a personality when two or more of its eight scores clear luck's bar, all pointing one way (the composite); luck's bar
is the best score shuffled dates give across all 165 stocks, topped in only 5 of 100 shuffles. Stage one's gap-fill test paired each gap
with another day's range, and news days bring both, so 155 stocks passed. The corrected test keeps each day's own range and flips only its
direction: 9 clear, and the top five are freeze A's five with the same rule.

Freeze C. A stock's residual gap is its own overnight move: its gap minus beta (the share of NIFTY's gap it copies) times NIFTY's gap. In 23
stocks it repeats the next night more often than luck allows (trend); C takes the five where it repeats most and holds each overnight in its
direction. On TRAIN, the years that chose them and so flattering, that kept +0.061% to +0.177% a trade after cost, t-stat 3.0 to 7.1 (the
average in luck-wobbles from zero).

## The registered rows, printed as written

Rows 58 and 59 of research/roadmap.md, registered 2026-10-01 before any holdout was read. The copy held in 58_refreeze.py matches the
roadmap word for word.

```
| 58 | STOCK SCREEN, FREEZE B: the corrected gap-fill null (AMENDMENT registered 2026-10-01 after TRAIN exposed the defect,
before any holdout was read) | re-run row 21 with the gap-fill null replaced by one that keeps each day's own range and
randomises only its direction; everything else unchanged; take the top five by composite and attach rules by row 22's fixed
table; hash and timestamp to results/22b_frozen_rules.json | row 20's TRAIN arrays only, hard-clipped at 2021-12-31; the agent
may not read anything row 23 writes | TRAIN only; graded by stage 2b on the same holdout as freeze A | as row 23 | as row 23,
but with THREE freezes and up to fifteen rules on one holdout the family bar for any claimed pass is t above about 2.9, not 2.6 |
not run | PROPOSED |

| 59 | STOCK SCREEN, FREEZE C: the residual-gap trend (AMENDMENT registered 2026-10-01 from row 21's TRAIN results, before any
holdout was read) | the five stocks whose residual gap, their own overnight move with beta times NIFTY's removed, has the
largest positive lag-1 autocorrelation beyond its null bar on BOTH close-to-close and open-to-open definitions where applicable;
rule from row 22's fixed table: at the close go in the direction of today's residual gap, exit at the next open, stock futures,
unhedged as primary and NIFTY-hedged as a second column; hash and timestamp to results/22c_frozen_rules.json | as row 58 | as
row 58 | stock futures from costs.py | as row 58 | not run | PROPOSED |
```

## Freeze B: the corrected gap-fill test

One row is one frozen name, all with the rule 'fade a big opening gap at the open toward yesterday's close, cash intraday'; the scores are
defined in results/20_stock_screen.md (autocorrelation: does today's move predict tomorrow's; variance ratio and Hurst: do moves cancel out
over 5, 20 or more days), and z is luck-wobbles from zero, negative when big gaps come back (reversion).

| stock      | scores beyond luck's bar                                                            | how many (composite)   | big gaps that came back / ran on as far   | gap-fill score, corrected (z)   | rank in freeze A   | TRAIN profit a trade after cost, %   |
|:-----------|:------------------------------------------------------------------------------------|:-----------------------|:------------------------------------------|:--------------------------------|:-------------------|:-------------------------------------|
| MARICO     | daily autocorrelation, 5-day variance ratio, 20-day variance ratio, Hurst, gap-fill | 5                      | 80% / 65%                                 | -9.07                           | 1                  | +0.412                               |
| DABUR      | daily autocorrelation, 5-day variance ratio, 20-day variance ratio, Hurst, gap-fill | 5                      | 81% / 67%                                 | -8.51                           | 2                  | +0.366                               |
| GODREJCP   | 20-day variance ratio, Hurst, gap-fill                                              | 3                      | 79% / 68%                                 | -6.11                           | 4                  | +0.355                               |
| OBEROIRLTY | 20-day variance ratio, Hurst, gap-fill                                              | 3                      | 77% / 68%                                 | -5.39                           | 3                  | +0.538                               |
| TRENT      | Hurst, gap-fill                                                                     | 2                      | 84% / 67%                                 | -11.85                          | 5                  | +0.686                               |

What this table says: all five clear with room (the corrected gap-fill bar is 3.46); the only change from freeze A is that GODREJCP and
OBEROIRLTY swap ranks 3 and 4, and every rule and TRAIN profit is A's to the last digit.

## Freeze C: the residual-gap trend

One row is one frozen name on TRAIN after the futures cost of 0.0568% a round trip, about 247 trades a year each; the autocorrelation runs
from -1 to +1, above 0 when today's residual gap and tomorrow's point the same way, its z must clear luck's bar of 3.36, and the hedged
version also sells beta times the position in NIFTY futures.

| stock      | share of NIFTY's gap it copies (beta)   | residual gap repeats (autocorrelation)   | luck-wobbles (z)   | profit a trade after cost, %   | profit in luck-wobbles (t-stat)   | NIFTY-hedged profit a trade after cost, %   | NIFTY-hedged, in luck-wobbles (t-stat)   |
|:-----------|:----------------------------------------|:-----------------------------------------|:-------------------|:-------------------------------|:----------------------------------|:--------------------------------------------|:-----------------------------------------|
| CHOLAFIN   | 0.95                                    | +0.296                                   | 8.50               | +0.177                         | 7.07                              | +0.120                                      | 5.27                                     |
| BALKRISIND | 0.75                                    | +0.207                                   | 6.17               | +0.074                         | 2.97                              | +0.028                                      | 1.19                                     |
| TATAPOWER  | 0.94                                    | +0.103                                   | 5.18               | +0.061                         | 3.42                              | -0.023                                      | -1.67                                    |
| JKCEMENT   | 0.71                                    | +0.202                                   | 5.16               | +0.097                         | 3.76                              | +0.053                                      | 2.13                                     |
| RAIN       | 1.08                                    | +0.147                                   | 5.13               | +0.123                         | 4.49                              | +0.053                                      | 2.16                                     |

What this table says: all five made money after cost in TRAIN, CHOLAFIN most, but the hedge's second futures round trip costs 0.04% to 0.06%
a trade more and turns TATAPOWER into a loss.

Worth noticing: CHOLAFIN, BALKRISIND, JKCEMENT made most of their TRAIN profit in 2010-2014 and kept +0.05%, +0.00%, +0.02% a trade in
2015-2021, while TATAPOWER and RAIN did better later. RAIN beat INDHOTEL to fifth place by 0.006 of a z, and ranking by the raw
autocorrelation instead would have picked ABFRL and CADILAHC in place of TATAPOWER and RAIN.

## Hashes, overlaps and HDFCBANK

Each frozen file carries a SHA-256 hash of its rules, a fingerprint that changes if one character of a rule changes; the holdout must check
it with verify() in 22_freeze_rules.py before reading any later data.

Freeze B: results/22b_frozen_rules.json, frozen 2026-10-01T03:09:53+05:30, SHA-256
b94c1bfe3482b2a822c2dc76ba7969a16f542e9f21c49030f43f8aea0a2c710f.

Freeze C: results/22c_frozen_rules.json, frozen 2026-10-01T03:09:53+05:30, SHA-256
1988d790b41c5f75d590ec14848689937d5b326560ec85c657e4f2e46b41a455.

Overlap: freeze B holds the same five names as freeze A, and freeze C shares none with A or B, so the three freezes put 10 distinct rules on
the holdout. Drawing the corrected test's coin flips from another random stream picks the same five in the same order.

HDFCBANK under the corrected test: its one score beyond the bar is gap-fill, now pointing to trend (after a big gap it ran on as far 73% of
the time and came back 67%), a composite of 1, which does not beat luck's bar of 1; it ranks 72 of 165, and on the residual gap, z 1.24, it
ranks 117 of 165. Terms not glossed here: GLOSSARY.md.

Three freezes, A, B and C, will now be graded on the same holdout (2022-01-01 to 2026-05-15, which no rule has seen), so any claimed pass
must clear a t-stat of about 2.9, not 2.6, because more rules tried on the same data give luck more chances.

## The three things to take away

1. Fixing the gap-fill luck test still leaves 9 of 165 stocks with a personality, and the top five are freeze A's five with the same fade:
the fair test agrees their big gaps really do come back, so freeze B adds no new rule.

2. Freeze C is the one new bet: CHOLAFIN, BALKRISIND, TATAPOWER, JKCEMENT, RAIN, whose own overnight moves tend to repeat. In TRAIN three of
them earned mostly before 2015, and every trade enters at the official close, an average price no single order gets.

3. HDFCBANK still has no personality: under the fair test its big gaps ran on a little more often than they came back. With three freezes on
one holdout, a pass needs a t-stat above about 2.9.
