Does any F&O stock show a personality that beats luck in 2010-2021? YES. 13 of 165 stocks clear the null bar. Frozen: MARICO, DABUR, OBEROIRLTY, GODREJCP, TRENT, all with the gap-fill fade at the open, cash intraday.

The design expected little, because F&O eligibility selects the most liquid stocks, which is exactly where the documented short-term
reversal is weakest.

What was tested. The 197 stocks with NSE futures on 2021-12-31 were looked up in eod2's daily prices; 165 had clean prices for at least
1,500 days of 2010-2021. Each got eight scores: does today's move predict tomorrow's (autocorrelation), do moves pile up or cancel over 5
and 20 days (variance ratio), does the price wander more or less than chance (Hurst), do big opening gaps fill, and does a stock's own
overnight move, the market's share taken out, repeat (the residual gap).

What happened. Luck was measured by the null: the dates shuffled 300 times, all stocks together, which keeps each day's market move and
wipes out memory. 13 stocks have two or more scores beyond luck's bar pointing the same way (the composite), all to reversion, which luck
managed in 2 of 300 shuffles. But all 13 lean on gap-fill, whose luck test was too easy: it passed 155 stocks. Leaving it out, 11 still
clear, and DABUR, GODREJCP, MARICO, OBEROIRLTY clear every way.

The catch. All five frozen names got the gap-fill rule, because its inflated score outranked the rest. In TRAIN the fade made +0.35% to
+0.69% a trade after cost with four winners in five: too good to be true. Most of it sits in the official opening price, often a price that
never traded again that day, and the holdout reads the same kind of price, so a pass there would not prove the money can be collected.

HDFCBANK, the owner's example, shows no personality: going sideways for years is not the same as springing back. None of its seven honest
scores clears its bar. The only one that does is the broken gap-fill, and the fair check says the opposite: after a big gap it carried on
further (73% of the time) more often than it came back to yesterday's close (67%). It ranks 110 of 165.

Nothing after 2021-12-31 has been looked at: every price loader stops reading at that date and asserts it. The only later facts used are
symbol renames, to find each file, and today's lot sizes, read after the freeze. The holdout (row 23) grades these five frozen rules on
2022-01-01 to 2026-05-15 next; the frozen file's hash is 9885fcaea640d9e5.

# Steps 20-22 - the stock personality screen: universe, scores, the luck bar, and five frozen rules (TRAIN 2010-2021)

Terms are explained in plain words in GLOSSARY.md (project root); the new ones are defined below at first use.

## Words used in this file

**F&O stock**: a stock with futures and options on NSE. On 2021-12-31 there were 197.

**TRAIN / holdout**: TRAIN is 2010-2021, where everything here was measured; the holdout is 2022-01-01 to 2026-05-15, not yet read.

**gap / session**: the gap is today's open against yesterday's close (overnight); the session is today's close against today's open.

**close-to-close / open-to-open**: a day's move measured between two closes, or between two opens.

**autocorrelation**: whether today's move predicts tomorrow's, from -1 to +1. Below 0 means moves tend to reverse (reversion), above 0 that
they continue (trend).

**variance ratio**: how big 5- or 20-day moves are against what the daily moves predict. Below 1: moves cancel out (reversion); above 1:
they pile up (trend).

**Hurst**: how fast the price wanders away from where it was over weeks and months. 0.5 is a random walk; below it drifts back (reversion),
above it keeps going (trend).

**beta**: how much of the market's overnight move a stock copies: 1.04 means 1.04% when NIFTY gaps 1%.

**residual**: what is left of a stock's gap after taking out beta times NIFTY's gap: the stock's own overnight news.

**z**: how many luck-wobbles a score sits from zero. Here negative always means reversion and positive trend.

**null**: what luck alone produces: the same data with its memory destroyed by shuffling the dates. Here 300 shuffles.

**bar**: the 95th percentile of luck: the strongest score luck produced across all stocks, beaten in only 5 of 100 shuffles.

**composite**: how many of a stock's eight scores clear their bars, all pointing the same way; 0 if they point both ways (mixed).

## The registered rows, printed as written

Rows 20, 21 and 22 of research/roadmap.md, amended 2026-10-01 before any data was read. The copy held inside each of the three scripts
matches the roadmap word for word.

```
| 20 | STOCK PERSONALITY SCREEN, part 1: universe, data and metrics (AMENDED 2026-10-01 before any data was read; design in
research/stock-personality-design.md) | universe = every stock with NSE futures on 2021-12-31, from that day's F&O bhavcopy, the
only survivorship-free choice; data = eod2 adjusted daily; drop or trim any stock with a single-day move beyond +100% or -50% as
row 34 did, and any stock with fewer than 1,500 TRAIN days. Per stock on TRAIN only: lag-1 autocorrelation of daily, session and
gap returns; variance ratio at 5 and 20 days, heteroskedasticity-robust; Hurst by DFA; the vol-scaled gap-fill rate; and the
residual gap (stock gap minus beta times NIFTY's gap) and whether today's residual session predicts it. EVERY autocorrelation,
variance-ratio and Hurst metric is computed on close-to-close AND on open-to-open returns, and counts only when both agree in
sign, because the official close is a 30-minute average that creates false autocorrelation (step 1b). Composite = count of
metrics beyond their null bar, sign-consistent. Report where HDFCBANK sits on every metric | eod2_data (GitHub, about 1.3 GB);
one NSE F&O bhavcopy for 2021-12-31; `NIFTY 50_day.csv` for beta | TRAIN 2010-01-01 to 2021-12-31, AMENDED from 2015 for power:
the design's own arithmetic puts a Hurst of 0.55 at about 1,500 days, so 2015-2021's 1,730 days sits at the threshold; every
loader hard-clips at 2021-12-31 with an assertion | none; a measurement | none; row 21 grades it | not run | PROPOSED |

| 21 | STOCK PERSONALITY SCREEN, part 2: the nulls | time-series metrics: 300 repetitions, each ONE permutation of the date
index applied to every stock jointly, which keeps the shared market structure and destroys each stock's memory, plus a 20-day
block version; GAP-FILL gets its own null, shuffling the pairing of each stock's gaps with its session paths within that stock,
because a joint date permutation keeps each day intact and cannot test it. On every repetition record the best single metric and
the best composite across all stocks; the 95th percentile is the bar | row 20's TRAIN arrays only | TRAIN only | none | a stock
has a personality only if its composite beats the null's 95th percentile of the best composite | not run | PROPOSED |

| 22 | STOCK PERSONALITY SCREEN, part 3: freeze | take the top five stocks by composite, whether or not they clear row 21's bar,
so the holdout can test whether TRAIN's best hold up; attach to each ONE rule from this FIXED table, chosen by the stock's
strongest metric: negative daily autocorrelation, at the close go against today's move, exit next close, stock futures;
positive, go with it; session autocorrelation, enter at the pre-open auction price and exit at the close, cash intraday, which
is fillable and shortable; gap autocorrelation and residual gap, close to next open, futures, residual rule unhedged with the
NIFTY-hedged version shown; variance ratio and Hurst, hold 5 or 20 days, futures; gap-fill, fade at the auction open toward
yesterday's close, cash intraday. Write the five with their rules, parameters and the TRAIN numbers to
results/22_frozen_rules.json with a SHA-256 hash and timestamp | rows 20 and 21 | TRAIN only | none | the frozen file exists
with a hash before any post-2021 data is loaded | not run | PROPOSED |
```

## The data, and what was read from NSE

eod2_data was cloned from GitHub (BennyThadikaran/eod2_data, depth 1), not from NSE: 0.61 GB on disk with its git folder (GitHub's 1.3 GB
includes the history a depth-1 clone skips), 3,740 daily files. Free disk when this report was written: 20.2 GB. Every file carries Date,
Open, High, Low, Close, Volume, Series, TOTAL_TRADES, QTY_PER_TRADE, DLV_QTY.

There is no last-traded price, only NSE's official close, a 30-minute average. So the one score that needed it, 'does today's residual
session predict tomorrow's residual gap', is dropped: both sides share that close with opposite signs, so any error in it pushes the answer
towards a false reversal.

Two NSE requests were made, as allowed, never in a retry loop. (a) The F&O bhavcopy for 2021-12-31, NSE's end-of-day file (legacy URL, file
45's user agent and cookie visit), fetched 2026-10-01: 197 stocks with futures, saved as data/fo_stocks_2021-12-31.csv. (b) The current lot-
size file, after the freeze: 2026-10-01 02:40:15 HTTP 200.

NIFTY's gaps and the betas come from data/NIFTY 50_day.csv through the same date-clipped loader. NIFTY's own open in 2010 sits almost on the
previous close, so in 2010 a stock's residual gap is close to its raw gap.

One row is one outcome for the stocks that had futures on 2021-12-31.

| what happened to the stock            |   stocks | which, or why                                                                                                                                                                    |
|:--------------------------------------|---------:|:---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| screened (kept)                       |      165 | 11 of them found under a later name through eod2's ISIN history, e.g. AMARAJABAT in are&m.csv, CADILAHC in zyduslife.csv, GMRINFRA in gmrairport.csv, GUJGASLTD in gujenergy.csv |
| no eod2 file                          |        3 | HDFC (merged into HDFC Bank, 2023); IDFC (its ISIN history ends 2024-10-09); MINDTREE (merged into LTI, 2022)                                                                    |
| dropped: a split-sized one-day move   |        3 | ADANIENT 2015-06-03 close-to-close -83%; STAR 2013-12-19 close-to-close -58%; TATACHEM 2020-03-04 close-to-close -57%                                                            |
| dropped: fewer than 1,500 TRAIN days  |       26 | listed after about 2015, e.g. ABCAPITAL, ALKEM, AUBANK, BANDHANBNK, CROMPTON, DALBHARAT; closest ALKEM and LALPATHLAB at 1,485                                                   |
| all stocks with futures on 2021-12-31 |      197 |                                                                                                                                                                                  |

What this table says: 165 of 197 (84%) stocks are screened. The three with no file are companies that ceased to exist after 2021, so even
this list keeps a little survivorship (only names that survived to be in eod2 are here).

Worth noticing: every match was checked by the ratio of the 2021-12-31 futures close to eod2's close that day. 151 of 194 sit within 2% of 1
(the futures premium); 43 sit within 2% of a split or bonus factor from after 2021 (6/5, 5/4, 4/3, 3/2, 2, 9/4, 3, 4, 5, 10 or 20); 0 fit
neither, so every file is the right company.

House hygiene from rows 34 and 37: stock-years whose median adjusted close is under Rs 10 are blanked, because prices rounded to Rs 0.01
manufacture reversal (6 kept stocks affected: BAJFINANCE 2010,2011,2012, FSL 2012, GRANULES 2010,2011, IDEA 2020, MOTHERSUMI 2010, NBCC
2012,2013). Days with the open exactly on the previous close: median 5.2% of days.

## The luck bar for each score

One row is one score. Luck's bar is in z units: a stock clears when its score is further from zero than this. For the four 'both versions'
scores the weaker of the close-to-close and open-to-open z counts, and only if they agree.

| score                                                                       | reversion looks like   |   luck's bar |   stocks beyond it, reversion |   stocks beyond it, trend |   bar in the 20-day-block shuffle |
|:----------------------------------------------------------------------------|:-----------------------|-------------:|------------------------------:|--------------------------:|----------------------------------:|
| daily move predicts tomorrow's (autocorrelation, both versions)             | below 0                |         2.25 |                             3 |                         0 |                              3    |
| moves pile up or cancel over 5 days (variance ratio, both versions)         | below 1                |         2.3  |                             6 |                         0 |                              4.18 |
| moves pile up or cancel over 20 days (variance ratio, both versions)        | below 1                |         2.16 |                             9 |                         1 |                              3.78 |
| wanders further or less far than chance (Hurst, both versions)              | below 0.5              |         2.2  |                            11 |                         0 |                              3.7  |
| today's session predicts tomorrow's session                                 | below 0                |         3.57 |                             0 |                         4 |                              4.58 |
| today's gap predicts tomorrow's gap                                         | below 0                |         3.39 |                             0 |                         7 |                              7.54 |
| the stock's own gap, market share removed, predicts the next (residual gap) | below 0                |         3.36 |                             0 |                        23 |                              8.32 |
| big opening gaps get filled (gap-fill)                                      | fills more than chance |         3.45 |                           155 |                         0 |                              3.45 |

What this table says: gap-fill clears in 155 of 165 stocks, every other score in at most 23; the residual gap is the broadest real effect,
and it points to trend.

Worth noticing: the 20-day-block shuffle keeps 19 of every 20 neighbouring days together, so for the 1-day and 5-day scores its bar sits on
the real values by construction; it is a fair second test only for the 20-day variance ratio and Hurst. Under its bars 1 stock clears:
POWERGRID (daily autocorrelation, gap-fill).

## The stocks that beat luck

One row is one of the 13 stocks whose composite beats luck's composite bar of 1. The last three columns come from checks added after the
run; they do not change the grade or the choice.

| stock      | scores clearing their bar                                                           |   composite |   luck reaches it (p) | gap-fill: filled / carried on   |   composite without gap-fill |   with the fair gap-fill test | frozen   |
|:-----------|:------------------------------------------------------------------------------------|------------:|----------------------:|:--------------------------------|-----------------------------:|------------------------------:|:---------|
| MARICO     | daily autocorrelation, 5-day variance ratio, 20-day variance ratio, Hurst, gap-fill |           5 |                 0.003 | 80% / 65%                       |                            4 |                             5 | yes      |
| DABUR      | daily autocorrelation, 5-day variance ratio, 20-day variance ratio, Hurst, gap-fill |           5 |                 0.003 | 81% / 67%                       |                            4 |                             5 | yes      |
| OBEROIRLTY | 20-day variance ratio, Hurst, gap-fill                                              |           3 |                 0.003 | 77% / 68%                       |                            2 |                             3 | yes      |
| GODREJCP   | 20-day variance ratio, Hurst, gap-fill                                              |           3 |                 0.003 | 79% / 68%                       |                            2 |                             3 | yes      |
| TRENT      | Hurst, gap-fill                                                                     |           2 |                 0.01  | 84% / 67%                       |                            1 |                             2 | yes      |
| TORNTPHARM | Hurst, gap-fill                                                                     |           2 |                 0.01  | 82% / 68%                       |                            1 |                             2 |          |
| PIIND      | 20-day variance ratio, gap-fill                                                     |           2 |                 0.01  | 79% / 62%                       |                            1 |                             2 |          |
| GSPL       | 20-day variance ratio, gap-fill                                                     |           2 |                 0.01  | 81% / 71%                       |                            1 |                             2 |          |
| SUNPHARMA  | Hurst, gap-fill                                                                     |           2 |                 0.01  | 75% / 70%                       |                            1 |                             1 |          |
| APOLLOHOSP | Hurst, gap-fill                                                                     |           2 |                 0.01  | 77% / 71%                       |                            1 |                             1 |          |
| SUNTV      | 20-day variance ratio, gap-fill                                                     |           2 |                 0.01  | 78% / 76%                       |                            1 |                             1 |          |
| HCLTECH    | 5-day variance ratio, gap-fill                                                      |           2 |                 0.01  | 72% / 73%                       |                            1 |                             1 |          |
| ITC        | Hurst, gap-fill                                                                     |           2 |                 0.01  | 73% / 70%                       |                            1 |                             1 |          |

What this table says: all 13 point to reversion and all need gap-fill; 4 of them, DABUR, GODREJCP, MARICO, OBEROIRLTY, still clear with gap-
fill left out and with the fair test.

Worth noticing: because the broken gap-fill hands almost every stock one point, a composite of 2 needed only one other score beyond its bar,
which luck produced somewhere among 165 stocks in 28% of shuffles, not 5%. That is the size of the overstatement.

Also worth noticing: the residual gap points to trend beyond its bar in 23 stocks, the broadest stock-level effect here, but the sign rule
scores them 0 because gap-fill votes reversion. Without gap-fill, ABFRL, BALKRISIND, CHOLAFIN, JKCEMENT, RAMCOCEM, TATAPOWER, TVSMOTOR clear
on trend.

## The five frozen rules, and what they did in TRAIN

One row is one frozen rule run on its own stock over TRAIN, after the cash intraday cost of 0.0352% a round trip. These are in-sample
figures on the data that chose the stock, so they flatter; they are here for the holdout to reproduce before it reads 2022.

| stock      | chosen by            | rule                                                                       |   trades a year | reached yesterday's close   | trades that made money   |   profit per trade after cost, % |   t-stat |   worst trade, % |
|:-----------|:---------------------|:---------------------------------------------------------------------------|----------------:|:----------------------------|:-------------------------|---------------------------------:|---------:|-----------------:|
| MARICO     | gap-fill (reversion) | fade a big opening gap at the open toward yesterday's close, cash intraday |           134.6 | 80%                         | 1342 of 1614 (83%)       |                            0.412 |    13.63 |            -6.68 |
| DABUR      | gap-fill (reversion) | fade a big opening gap at the open toward yesterday's close, cash intraday |           135   | 81%                         | 1357 of 1618 (84%)       |                            0.366 |    14.35 |            -6.91 |
| OBEROIRLTY | gap-fill (reversion) | fade a big opening gap at the open toward yesterday's close, cash intraday |           142.8 | 77%                         | 1290 of 1579 (82%)       |                            0.538 |    11.16 |           -16.74 |
| GODREJCP   | gap-fill (reversion) | fade a big opening gap at the open toward yesterday's close, cash intraday |           135.3 | 79%                         | 1318 of 1622 (81%)       |                            0.355 |     8.6  |           -12.66 |
| TRENT      | gap-fill (reversion) | fade a big opening gap at the open toward yesterday's close, cash intraday |           140   | 84%                         | 1482 of 1678 (88%)       |                            0.686 |    18.32 |           -14.41 |

What this table says: in TRAIN the fade made money after cost on 5 of 5 stocks; the best, TRENT, kept +0.686% a trade (about Rs 1,372 on a
Rs 2 lakh position).

Worth noticing: the fill is counted when the day's range reaches yesterday's close; between 1% and 3% of the counted fills touched it
exactly, where a real limit order may not have filled, so the TRAIN figure is a ceiling on that side too.

Every parameter is in results/22_frozen_rules.json: signal, threshold (half the standard deviation of the previous 20 days' gaps), entry at
the official open, target at yesterday's official close, exit at the official close, no stop, cost function. Frozen
2026-10-01T02:40:15+05:30, SHA-256 of the rules block 9885fcaea640d9e5bb691340d40d9a1743c77aba62539d507c220ed5cffe061d.

## Why the TRAIN profit is too good to take at face value

A t-stat of 8 to 18 and four winners in five on a rule this simple, in liquid stocks, would be one of the best trades anywhere, so it was
checked. One row is one frozen stock; 'the open was the day's extreme' means the official open was the day's high after a gap up (low after
a gap down), a price that never traded again that day.

| stock      |   profit per trade after cost, 2010-2014, % |   profit per trade after cost, 2015-2021, % | open was the day's extreme, 2010-2014   | open was the day's extreme, 2015-2021   |
|:-----------|--------------------------------------------:|--------------------------------------------:|:----------------------------------------|:----------------------------------------|
| MARICO     |                                       0.734 |                                       0.187 | 30%                                     | 13%                                     |
| DABUR      |                                       0.592 |                                       0.219 | 24%                                     | 9%                                      |
| OBEROIRLTY |                                       1.089 |                                       0.217 | 31%                                     | 14%                                     |
| GODREJCP   |                                       0.757 |                                       0.11  | 26%                                     | 13%                                     |
| TRENT      |                                       0.954 |                                       0.494 | 32%                                     | 17%                                     |

What this table says: the profit was largest in 2010-2014, when the open was most often the day's extreme, and shrank in 2015-2021 as that
share fell. The profit lives in the opening print.

Across all 165 screened stocks the same fade shows a TRAIN profit after cost in 151: a median +0.412% a trade in the third whose futures
traded least on 2021-12-31, +0.164% in the most traded third; RELIANCE -0.054%, INFY -0.005%, HDFCBANK +0.119%, TCS +0.084%.

This is file 34's lesson again: a rule that trades at a single stock's opening print shows a big t-stat for as long as that print stays
noisy. The open here is the pre-open auction price, which an order placed in the auction does get; whether a Rs 2 lakh order gets it without
moving it is what daily prices cannot say.

## Where HDFCBANK sits on every score

One row is one score for HDFCBANK. For the single-series scores the value column holds that one series; for gap-fill it holds the share of
big gaps filled and, beside it, the share that carried on instead.

| score                   |   close-to-close value | open-to-open value   |   score in z |   luck's bar |   rank of 165 (1 = most reversion) | clears            |
|:------------------------|-----------------------:|:---------------------|-------------:|-------------:|-----------------------------------:|:------------------|
| daily autocorrelation   |                  0.031 | -0.133               |         0    |         2.25 |                                 61 | no                |
| 5-day variance ratio    |                  0.945 | 0.788                |        -0.81 |         2.3  |                                 42 | no                |
| 20-day variance ratio   |                  0.853 | 0.694                |        -0.94 |         2.16 |                                 43 | no                |
| Hurst                   |                  0.454 | 0.448                |        -1.47 |         2.2  |                                 31 | no                |
| session autocorrelation |                 -0.017 |                      |        -0.58 |         3.57 |                                 57 | no                |
| gap autocorrelation     |                  0.008 |                      |         0.23 |         3.39 |                                 40 | no                |
| residual gap            |                  0.021 |                      |         1.24 |         3.36 |                                 49 | no                |
| gap-fill                |                  0.669 | carried on 0.732     |        -6.53 |         3.45 |                                136 | yes (broken test) |

What this table says: the daily score is zeroed because its two versions disagree (close-to-close +0.031, open-to-open -0.133); the 5-day,
20-day and Hurst scores lean to reversion but sit well inside luck's bar; gap-fill is the only one that clears, and that is the broken test.

## What the test capital can carry, and how many bets a year

One row is one frozen name. The 2021 lot and contract value come from that day's bhavcopy (traded value divided by contracts); today's lot
comes from NSE's lot-size file. A 2026 contract value needs a 2026 price, which this stage may not read.

| stock      |   lot today (NSE file) |   lot on 2021-12-31 |   contract value on 2021-12-31, Rs |   futures margin at 13% (2021 value), Rs |   cash intraday position, Rs |
|:-----------|-----------------------:|--------------------:|-----------------------------------:|-----------------------------------------:|-----------------------------:|
| MARICO     |                   1200 |                 997 |                            514,077 |                                   66,830 |                      200,000 |
| DABUR      |                   1250 |                1244 |                            722,804 |                                   93,965 |                      200,000 |
| OBEROIRLTY |                    350 |                 699 |                            605,354 |                                   78,696 |                      200,000 |
| GODREJCP   |                    500 |                 498 |                            484,915 |                                   63,039 |                      200,000 |
| TRENT      |                    225 |                 718 |                            766,384 |                                   99,630 |                      200,000 |

What this table says: the frozen rules trade cash intraday, which has no lot, so the test capital carries all 5 at once at Rs 2 lakh each without
leverage. In futures, one lot of each at 13% margin, 5 of 5 fit.

The 13% is the project's NIFTY margin, not a SPAN run; single-stock margins are set per stock and are likely higher, so the futures count is
a ceiling.

The Sharpe-law inputs (TRAIN, in-sample): the five rules together make about 688 bets a year, each keeping +0.472% on a 1.51% wobble. If the
bets were independent that would promise a Sharpe of 8.22 (return over its wobble, a year).

They are not independent: 87% of trading days with a bet have two or more of the five betting at once, because big gaps come on market-wide
news. The equal-weight book actually shows a Sharpe of 7.06 in TRAIN, in-sample and on the opening print. Many bets a year is the structural
reason a stock screen could work where the index rows could not.

## What the holdout (row 23) must do

Call verify() from 22_freeze_rules.py first; it refuses unless the rules block hashes to the frozen value. Read the prices from each rule's
eod2_file, run the same +100% / -50% check on the holdout window (eod2 leaves demergers unadjusted), and stop a name on the date its futures
stop.

Reproduce the TRAIN numbers in results/22_frozen_rules.json before reading 2022. Grade on row 23's gate: profit after cost above zero with t
above 2.6, at least 50 trades, and positive at the risk-managed size on the test capital.

What to expect: the holdout reads the same kind of opening print, so the fade may well still show a profit on paper, nearer TRAIN's later
years than its early ones. A pass would not show the money can be collected; the test that can is row 24's live log of the auction price
against the first trades after it.

## The three things to take away

1. YES on the registered rule: 13 of 165 F&O stocks beat luck's bar in 2010-2021, all leaning to reversion. But the registered gap-fill test
was too easy and props up all 13; with it fixed or left out, 4 survive every way: DABUR, GODREJCP, MARICO, OBEROIRLTY.

2. The frozen five are MARICO, DABUR, OBEROIRLTY, GODREJCP, TRENT, all with the gap-fill fade at the open, cash intraday, because the
inflated gap-fill score outranked everything. For these five the fair check agrees their gaps really do come back, so the rule is not an
empty artefact; the holdout will say whether it pays.

3. HDFCBANK has no personality: sideways is not springy. The broadest real stock-level effect is the opposite of the owner's hunch, a trend
in the residual gap of 23 stocks, a lead for a separately registered test, not for these five.
