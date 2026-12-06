Is it working after cost? YES, as history (BANKNIFTY weeklies ended Nov 2024). It earns about Rs 3,544 per week on the test capital at the risk-managed size, and the worst run on record cost Rs 189,881 (19% of capital).

# Row 82 - row 77's Monday-to-Friday strangle on BANKNIFTY, FINNIFTY and MIDCPNIFTY

BANKNIFTY lost its weekly expiry in November 2024, so this tests the mechanism only. In the TEST years 2021-01 to 2024-11 the sale made Rs
+87.3 a week per Rs 1 lakh of BANKNIFTY (t +4.17) and Rs +506 a week per lot of 15; in TRAIN, 2016-06 to 2020-12, Rs +57.2 per Rs 1 lakh (t
+1.96). Row 82 PASSES its gate.

## What was tested, what happened, what it means

Terms are explained in plain words in GLOSSARY.md (project root); new ones are glossed where they first appear. Every rupee figure is after
The discount broker's charges (costs.py) and the stated half-spread, per Rs 1 lakh of index notional (the index value the position stands for) unless
it says per lot.

What was tested. Row 77 sells NIFTY's next-week strangle (a put below the index and a call above it, both sold) at Monday's close and buys
it back at Friday's close, with the distance set by India VIX. India VIX is NIFTY's alone, so here each instrument measures its own expected
move from its own at-the-money straddle (the call plus the put at the strike nearest the forward), then sells the put and the call 1.5 of
those moves away. Same days, same buyback, three other weekly option markets.

What happened. BANKNIFTY, the graded instrument, made Rs +87.3 a week per Rs 1 lakh in TEST over 197 weeks, t-stat +4.17 (the luck-wobble
count: above 2 means luck alone rarely does it), and Rs +57.2 in TRAIN over 232 weeks. FINNIFTY: Rs +64.9 a week over 110 weeks (t +1.61);
MIDCPNIFTY: Rs +141.9 a week over 60 weeks (t +6.86); NIFTY: Rs +87.3 a week over 392 weeks (t +4.32).

What it means. Row 82 PASSES: TEST above zero with t above 2 and TRAIN above zero. BANKNIFTY has had no weekly expiry since November 2024,
so even a pass could not be traded today; FINNIFTY and MIDCPNIFTY lost theirs at the same time.

## The rule, as registered (row 82, printed as written)

```
| 82 | ROW 77'S RULE ON OTHER WEEKLY OPTIONS: BANKNIFTY, FINNIFTY AND MIDCPNIFTY, an independent replication (registered
2026-10-15 at the owner's request, before any of their option prices was read for it; row 64 did the same for the
closing dip) | for every calendar week in which the instrument listed weekly options: at the close of the week's first
trading day SELL the nearest listed expiry of that instrument falling after the week's calendar Friday (next week's
contract); India VIX is NIFTY's, so the move is the instrument's OWN: F = K + call - put at the strike traded that day
where call minus put is smallest in size (the parity forward), move m = (that strike's call + put) / (0.7979 x F), the
at-the-money straddle's implied one-standard-deviation move to expiry; put at the strike traded that day nearest F
exp(-1.5 m), call nearest F exp(+1.5 m), no distance cap ('always trade'); BUY BACK both at the close of the week's last
trading day (NSE close if the contract traded, else settlement; a strike absent from that day's file: Black-Scholes at
the entry move scaled to the days left x 1.25, at least intrinsic); a week whose last trading day is under 3 calendar
days after its first is skipped; both legs or no trade | NSE F&O bhavcopy for each entry and exit day only, fetched with
45_real_price_check.py's download() and parsed for the three symbols (stored in data/options/row82_chains.csv.gz) |
BANKNIFTY weekly era 2016-06 to 2024-11: TRAIN to 2020-12, TEST 2021-01 to 2024-11; FINNIFTY (2021-01 to 2024-11) and
MIDCPNIFTY (2023 to 2024-11) whole, reported; NIFTY with the same parity move on data/options/nifty_daily_panel.csv.gz
2019-02 to 2026-09, reported beside row 77's VIX version | costs.option_round_trip on each leg plus a STATED half-spread
each way of Rs 0.20 a unit (BANKNIFTY) and Rs 0.10 (FINNIFTY, MIDCPNIFTY, NIFTY), break-even spread reported; results
per Rs 1 lakh of index notional a week and per lot of 15 for BANKNIFTY (row 64's lot) | BANKNIFTY TEST profit per week
after cost above zero with t above 2 AND TRAIN above zero; worst week, worst run, by year reported | not run |
REGISTERED (2026-10-15), running |
```

## How the row's words were implemented (fixed before any outcome was computed)

```
HOW THE ROW'S WORDS WERE IMPLEMENTED (fixed before any outcome was computed; printed in the report)
    weeks      calendar weeks Monday to Sunday of r76.load_close()'s trading days (NIFTY's official calendar, as row 77
               and 82_fetch.week_days()); entry = the week's first trading day, exit = its last (a special weekend session
               in that calendar counts, as in row 77). A week belongs to the window, and to TRAIN or TEST, by its entry
               day (row 77 split by expiry; this row's periods are calendar months of weeks).
    weekly     "a week in which the instrument listed weekly options": the entry day's NSE file lists at least two
               expiries of the instrument from the entry day to 14 calendar days later (a monthly-only listing never has
               two expiries 14 days apart).
    contract   E = the nearest expiry of the instrument in the entry day's file falling after the week's calendar
               Friday. If E is more than 7 days after that Friday it is not "next week's contract": the week is skipped
               (this happens when next week's expiry was moved forward onto this week's Friday by a holiday).
    traded     a contract traded that day if its NSE contracts count is above zero and its NSE close above zero. Prices
               are NSE's daily close.
    move       on the entry day, in E's own chain: of the strikes where both the call and the put traded, the one where
               |call - put| is smallest (a tie goes to the lower strike); F = K + call - put; m = (call + put) /
               (0.7979 x F).
    strikes    put: the traded put strike nearest F exp(-1.5 m); call: the traded call strike nearest F exp(+1.5 m); a
               tie goes to the lower strike; no distance cap.
    buyback    at the exit close: NSE close if the contract traded that day; else NSE settlement if the row is there
               and above zero; else (absent from the file) r77.bs_price(F_exit, K, days left / 365, 1.25 x m /
               sqrt(entry days to expiry / 365)), which is the entry move scaled to the days left x 1.25, floored at
               intrinsic and Rs 0.05. F_exit = the exit day's parity forward of E found the same way (if no strike
               has both legs traded: the same on settlement prices; then UDiFF's underlying price).
    cost       per leg costs.option_round_trip(sale x u, buyback x u, legs=1) + 2 x half-spread x u, u units:
               u = 100,000 / F (Rs 1 lakh of index notional at the entry) or a fixed lot (15 BANKNIFTY, 65 NIFTY).
    grade      on the per-Rs-1-lakh series: BANKNIFTY TEST mean above zero with t above 2 AND TRAIN mean above zero.
               The per-lot-of-15 series is shown beside it; if the two disagree the report says so.
    t          mean / (standard deviation / sqrt(n)), standard deviation with n - 1.
    break-even the half-spread at which the period's mean is zero: mean(P&L with no spread) / mean(4 x u), Rs a unit.
    sizing     lots of 15 on the test capital with mclib.size_on_capital: margin 11% of notional per strangle lot (row 76's
               naked-strangle assumption, not a SPAN run), averaged over the TEST weeks; TEST mean a week; worst run
               over the whole BANKNIFTY record.
    NIFTY      the same steps on data/options/nifty_daily_panel.csv.gz (a band of strikes around the index), weeks
               from 2019-02-11 (row 77's first week) to entry 2026-09-30; "absent from the file" = absent from the
               stored band, as in row 77. Reported beside row 77's published always-trade VIX version, paired by week.
```

A lot of 15 is a fixed unit for comparison (row 64's lot); BANKNIFTY's real lot was 40, 20, 25 and 15 at different times between 2016 and
2024. The 11% margin is an assumption, not an exchange margin (SPAN) calculation.

## AMENDED AT REVIEW

One data quirk, found before any outcome was computed: twice NSE changed the expiry date of a MIDCPNIFTY contract while it was held. Week of
2023-08-14: the contract sold as expiring Wednesday 23 August was listed on the exit day as expiring Monday 21 August (MIDCPNIFTY's expiry
moved from Wednesday to Monday; the strike lists match). Week of 2024-01-15: the contract sold as expiring Monday 22 January expired on
Saturday 20 January, the exit day, because 22 January 2024 was declared a holiday. As registered, both legs would be 'absent from that day's
file' with no forward to price them, and the weeks would drop. Amended: when the sold expiry is missing on the exit day, the same contract
listed up to 3 days earlier is bought back. It applies to these 2 MIDCPNIFTY weeks only; no BANKNIFTY, FINNIFTY or NIFTY week is touched.

## The data and the weeks

NSE's daily F&O file (the bhavcopy: NSE's official end-of-day price list, one row per contract) was fetched once for each entry and exit
day: 874 of 874 needed days fetched (0 not fetched). Of the fetched files, 1 held no contract of the three symbols expiring within 21 days
(the weeks after the weekly contracts ended). NIFTY uses the project's stored daily option panel instead.

Special weekend sessions in NSE's calendar (the 2020 Budget Saturday, Diwali evening sessions, three Saturday sessions in 2024) count as the
week's last trading day, as in row 77; traded weeks that exited on one: BANKNIFTY 8, FINNIFTY 4, MIDCPNIFTY 3, NIFTY 9.

One row is one instrument. 'calendar weeks' counts every week of its window; each later column counts weeks skipped for that reason;
'traded' is what is left.

| instrument   | window             |   calendar weeks |   last trading day under 3 days after the first |   no weekly options listed |   no expiry within 7 days after the Friday |   no strike with both call and put traded |   traded |
|:-------------|:-------------------|-----------------:|------------------------------------------------:|---------------------------:|-------------------------------------------:|------------------------------------------:|---------:|
| BANKNIFTY    | 2016-06 to 2024-11 |              443 |                                               6 |                          3 |                                          0 |                                         5 |      429 |
| FINNIFTY     | 2021-01 to 2024-11 |              204 |                                               4 |                          2 |                                          0 |                                        88 |      110 |
| MIDCPNIFTY   | 2023-01 to 2024-11 |              100 |                                               2 |                          1 |                                          6 |                                        31 |       60 |
| NIFTY        | 2019-02 to 2026-09 |              398 |                                               6 |                          0 |                                          0 |                                         0 |      392 |

What this table says: BANKNIFTY traded 429 of 443 weeks; FINNIFTY traded 110 of 204 weeks; MIDCPNIFTY traded 60 of 100 weeks; NIFTY traded
392 of 398 weeks. Weeks without a listed weekly contract are the start and end of each instrument's weekly era.

BANKNIFTY's weeks with no strike where both next week's call and put traded at the entry close: 2016-06-06, 2016-07-04, 2016-12-05,
2020-03-23, 2020-03-30. The rule cannot measure the move then, so it does not trade. FINNIFTY's 88 such weeks are mostly 2021-2022, when its
next-week contract hardly traded on the entry day; MIDCPNIFTY's 31 are mostly its first months. Re-dated contracts bought back under their
new date (AMENDED AT REVIEW): 2.

2020-03-23 and 2020-03-30 are the March 2020 crash weeks. BANKNIFTY's TRAIN figure does not include them: at those Monday closes next week's
contract barely traded (on 2020-03-23 one call and two puts of the 1 April contract, at no common strike), so the rule had no move to
measure. They are disclosed, not re-priced: any price for them would be a rule chosen after seeing the result.

FINNIFTY's and MIDCPNIFTY's last traded weeks (FINNIFTY entry 2024-11-18, contract expiring 2024-11-26, MIDCPNIFTY entry 2024-11-18,
contract expiring 2024-11-25) sold the month's last contract: it was next week's contract, and a weekly expiring that week was still listed.

BANKNIFTY's one settlement-priced buyback: week of 2016-11-07, the 17,800 put sold at Rs 15.40, bought back at NSE's settlement price Rs
0.15 with the forward near 19,339 at entry; a sane price for a far out-of-the-money option.

One row is one instrument. The columns count bought-back legs (two a week) by where the buyback price came from: NSE's close (the contract
traded that day), NSE's settlement price (it did not trade), or the Black-Scholes formula (the strike was absent from the file, or for NIFTY
from the stored band).

| instrument   |   legs |   close |   settlement |   formula |   sold strike at the edge of the stored band |
|:-------------|-------:|--------:|-------------:|----------:|---------------------------------------------:|
| BANKNIFTY    |    858 |     857 |            1 |         0 |                                            0 |
| FINNIFTY     |    220 |     220 |            0 |         0 |                                            0 |
| MIDCPNIFTY   |    120 |     120 |            0 |         0 |                                            0 |
| NIFTY        |    784 |     749 |            0 |        35 |                                           15 |

What this table says: BANKNIFTY 1 of 858 (0%) legs at settlement and 0 of 858 (0%) by formula; FINNIFTY 0 of 220 (0%) legs at settlement and
0 of 220 (0%) by formula; MIDCPNIFTY 0 of 120 (0%) legs at settlement and 0 of 120 (0%) by formula; NIFTY 0 of 784 (0%) legs at settlement
and 35 of 784 (4%) by formula. The band-edge column (NIFTY only) counts weeks where the 1.5-move strike may have lain beyond the panel's
stored strikes, so the nearest stored strike was sold instead.

## Results per Rs 1 lakh of index notional

One row is one instrument and period. Columns: weeks traded; average rupees a week after cost per Rs 1 lakh of index notional; t-stat; share
of weeks that made money; worst single week; worst losing run (the largest fall of the running total from a high, added week by week);
average premium sold; and the half-spread a unit, each way, at which the period's average would be zero.

| instrument and period                      |   weeks |   Rs a week |    t |   weeks won % |   worst week Rs |   worst run Rs |   premium sold Rs |   break-even half-spread Rs/unit |
|:-------------------------------------------|--------:|------------:|-----:|--------------:|----------------:|---------------:|------------------:|---------------------------------:|
| BANKNIFTY TRAIN 2016-06 to 2020-12         |     232 |       57.21 | 1.96 |         79.31 |       -3,219.00 |       6,776.02 |            363.28 |                             3.69 |
| BANKNIFTY TEST 2021-01 to 2024-11 (graded) |     197 |       87.25 | 4.17 |         82.74 |       -2,168.75 |       2,834.26 |            289.37 |                             9.04 |
| BANKNIFTY whole 2016-06 to 2024-11         |     429 |       71.00 | 3.84 |         80.89 |       -3,219.00 |       6,776.02 |            329.34 |                             5.50 |
| BANKNIFTY since 2024                       |      43 |       74.75 | 2.15 |         76.74 |       -1,002.33 |       1,002.33 |            226.94 |                             9.48 |
| FINNIFTY whole 2021-01 to 2024-11          |     110 |       64.87 | 1.61 |         81.82 |       -2,181.00 |       2,181.00 |            267.42 |                             3.40 |
| FINNIFTY since 2024                        |      44 |       87.47 | 1.94 |         79.55 |       -1,113.68 |       1,113.68 |            260.00 |                             4.99 |
| MIDCPNIFTY whole 2023-01 to 2024-11        |      60 |      141.90 | 6.86 |         85.00 |         -414.27 |         414.27 |            239.24 |                             3.95 |
| MIDCPNIFTY since 2024                      |      42 |      152.45 | 6.19 |         90.48 |         -414.27 |         414.27 |            233.76 |                             4.60 |
| NIFTY cross-check 2019-02 to 2026-09       |     392 |       87.31 | 4.32 |         80.61 |       -3,184.81 |       5,281.58 |            309.22 |                             3.74 |
| NIFTY cross-check since 2024               |     140 |       54.89 | 3.36 |         79.29 |       -1,092.54 |       1,583.99 |            193.15 |                             3.41 |

What this table says: BANKNIFTY's graded TEST weeks averaged Rs +87.25 per Rs 1 lakh (t +4.17); its worst week was Rs -3,219 and its worst
run Rs 6,776 per Rs 1 lakh over the whole record. The TEST average would be zero at a half-spread of Rs 9.04 a unit against the Rs 0.20
charged.

## BANKNIFTY per lot of 15

One row is one period. Columns as above, in rupees per lot of 15 units (a fixed unit; the lot's notional rises with the index, so later
years weigh more than in the per-lakh table).

| instrument and period    |   weeks |   Rs a week |    t |   weeks won % |   worst week Rs |   worst run Rs |   premium sold Rs |
|:-------------------------|--------:|------------:|-----:|--------------:|----------------:|---------------:|------------------:|
| TRAIN 2016-06 to 2020-12 |     232 |      203.95 | 1.84 |         79.31 |      -12,774.60 |      27,125.83 |          1,341.52 |
| TEST 2021-01 to 2024-11  |     197 |      506.32 | 3.97 |         82.74 |      -13,961.74 |      18,370.60 |          1,729.05 |
| whole 2016-06 to 2024-11 |     429 |      342.80 | 4.09 |         80.89 |      -13,961.74 |      27,125.83 |          1,519.48 |
| since 2024               |      43 |      552.73 | 2.14 |         76.74 |       -7,262.50 |       7,262.50 |          1,692.63 |

What this table says: per lot of 15 the TEST weeks averaged Rs +506 (t +3.97), TRAIN Rs +204; the worst week cost Rs 13,962 a lot.

One row is a position size on the test capital. 'Risk-managed' is the most whole lots of 15 whose worst run on record stays at or under 20% of
capital; 'all-in' is the most the margin allows.

| size         |   lots of 15 |   margin needed, Rs |   profit per week, Rs |   worst losing run, Rs |   worst losing run, % of capital |
|:-------------|-------------:|--------------------:|----------------------:|-----------------------:|---------------------------------:|
| risk-managed |            7 |             477,729 |                +3,544 |               -189,881 |                               19 |
| all-in       |           14 |             955,458 |                +7,088 |               -379,762 |                               38 |

What this table says: at the risk-managed size of 7 lots it makes about Rs +3,544 per week and the worst run on record would have cost Rs
189,881; all-in at 14 lots the same run costs Rs 379,762, 38% of the capital.

## By year

One row is one calendar year of entry days. Columns: each instrument's average rupees a week per Rs 1 lakh after cost, and the number of
weeks it traded that year.

|   year | BANKNIFTY Rs/week   | BANKNIFTY weeks   | FINNIFTY Rs/week   | FINNIFTY weeks   | MIDCPNIFTY Rs/week   | MIDCPNIFTY weeks   | NIFTY Rs/week   | NIFTY weeks   |
|-------:|:--------------------|:------------------|:-------------------|:-----------------|:---------------------|:-------------------|:----------------|:--------------|
|   2016 | +79.5               | 27                | -                  | -                | -                    | -                  | -               | -             |
|   2017 | +30.6               | 52                | -                  | -                | -                    | -                  | -               | -             |
|   2018 | +32.9               | 52                | -                  | -                | -                    | -                  | -               | -             |
|   2019 | +81.4               | 52                | -                  | -                | -                    | -                  | +85.7           | 47            |
|   2020 | +73.3               | 49                | -                  | -                | -                    | -                  | +231.5          | 51            |
|   2021 | +111.0              | 51                | +951.4             | 2                | -                    | -                  | +89.9           | 51            |
|   2022 | +127.5              | 51                | -42.4              | 12               | -                    | -                  | +82.4           | 51            |
|   2023 | +34.8               | 52                | +36.4              | 52               | +117.3               | 18                 | +37.0           | 52            |
|   2024 | +74.7               | 43                | +87.5              | 44               | +152.4               | 42                 | +41.8           | 51            |
|   2025 | -                   | -                 | -                  | -                | -                    | -                  | +57.7           | 51            |
|   2026 | -                   | -                 | -                  | -                | -                    | -                  | +68.7           | 38            |

What this table says: BANKNIFTY made money in 9 of 9 years; its weakest year was 2017 (Rs +30.6 a week).

## BANKNIFTY's worst weeks

One row is one of BANKNIFTY's five worst weeks per Rs 1 lakh. Columns: entry and exit days, the contract's expiry, the forward F at entry,
the expected move m as % of F, each strike sold with what it was sold and bought back at (Rs a unit), and the week's result per Rs 1 lakh
and per lot of 15.

| entry      | exit       | expiry     |        F |   move m % |   put strike |   put sold |   put bought |   call strike |   call sold |   call bought |   Rs per 1 lakh |   Rs per lot of 15 |
|:-----------|:-----------|:-----------|---------:|-----------:|-------------:|-----------:|-------------:|--------------:|------------:|--------------:|----------------:|-------------------:|
| 2020-03-09 | 2020-03-13 | 2020-03-19 | 26,456.7 |        6.5 |     26,000.0 |      517.8 |      1,381.6 |      29,200.0 |        50.0 |          35.2 |        -3,219.0 |          -12,774.6 |
| 2023-01-23 | 2023-01-27 | 2023-02-02 | 42,917.9 |        2.8 |     41,200.0 |       57.4 |      1,005.1 |      44,700.0 |        30.1 |          11.7 |        -2,168.8 |          -13,961.7 |
| 2016-08-29 | 2016-09-02 | 2016-09-08 | 19,222.5 |        2.2 |     18,600.0 |       21.0 |          1.8 |      19,500.0 |        63.8 |         414.6 |        -1,731.1 |           -4,991.3 |
| 2019-03-11 | 2019-03-15 | 2019-03-20 | 28,035.7 |        2.1 |     27,200.0 |       42.4 |          6.1 |      29,000.0 |        13.9 |         514.8 |        -1,661.3 |           -6,986.2 |
| 2020-03-16 | 2020-03-20 | 2020-03-26 | 22,956.3 |       16.7 |     21,000.0 |      944.0 |      1,339.8 |      29,500.0 |        60.0 |           7.4 |        -1,509.6 |           -5,198.2 |

What this table says: the worst week, entered 2020-03-09, cost Rs 3,219 per Rs 1 lakh (Rs 12,775 a lot of 15); in a falling market the
nearest put that traded can sit much closer to the index than the 1.5-move target, and the rule sells it anyway (no cap).

## NIFTY cross-check: own-straddle move against row 77's India VIX move (reported, not graded)

Row 77's published always-trade 1.5-sigma strangle (results/77_trades_always.csv, per lot of 65, its own half-spread of Rs 0.05 a unit)
against the same rule with NIFTY's own straddle move (per lot of 65, the registered Rs 0.10 half-spread: Rs 13 a week more cost than row
77's). 386 weeks are in both; 6 only here, 0 only in row 77.

One row is one period of the weeks both versions traded. Columns: weeks, then each version's average rupees a week per lot of 65 and its
t-stat, the average difference, and how closely the two weekly results move together (correlation, 1 = in step).

| period             |   weeks |   own move Rs/week |   own move t |   row 77 VIX Rs/week |   row 77 t |   difference Rs/week |   difference t |   correlation |   own worst week |   row 77 worst week |   own worst run |   row 77 worst run |
|:-------------------|--------:|-------------------:|-------------:|---------------------:|-----------:|---------------------:|---------------:|--------------:|-----------------:|--------------------:|----------------:|-------------------:|
| all paired weeks   |     386 |             828.73 |         5.15 |               953.14 |       6.20 |              -124.74 |          -2.49 |          0.95 |       -22,047.57 |          -23,980.97 |       38,182.08 |          33,829.48 |
| 2019-02 to 2023-12 |     248 |             838.07 |         4.11 |               905.38 |       4.50 |               -67.77 |          -1.29 |          0.97 |       -22,047.57 |          -23,980.97 |       38,182.08 |          33,829.48 |
| since 2024         |     138 |             811.93 |         3.10 |             1,038.63 |       4.45 |              -226.70 |          -2.20 |          0.92 |       -17,565.34 |          -15,284.62 |       25,989.88 |          15,284.62 |

What this table says: on the 386 paired weeks the own-move version averaged Rs +829 a lot a week and row 77's VIX version Rs +953; their
weekly results correlate 0.95.

One row is one calendar year of the paired weeks: each version's rupees a week per lot of 65.

|   year |   weeks |   own_move |   row77_vix |
|-------:|--------:|-----------:|------------:|
|   2019 |      47 |        645 |         622 |
|   2020 |      51 |      1,305 |       1,459 |
|   2021 |      48 |        933 |         952 |
|   2022 |      50 |        864 |       1,021 |
|   2023 |      52 |        443 |         455 |
|   2024 |      49 |        529 |         722 |
|   2025 |      51 |        917 |       1,029 |
|   2026 |      38 |      1,035 |       1,460 |

What this table says: the own-move version was ahead in 1 of 8 years.

## Files

82_fetch.py (the data step), 82_other_weekly_options.py (this report), data/options/row82_chains.csv.gz (the three symbols' option rows for
every entry and exit day), results/82_fetch_days.csv (every needed day, fetched or not), results/82_weeks.csv (every instrument-week: the
trade or the reason it was skipped).
