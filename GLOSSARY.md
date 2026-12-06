# Glossary: every term the reports use, in plain words

Each entry: what it is, what a good and a bad value look like, and one example from this project.

**gross %** - what the trade made or lost before any costs. Per trade or per event, as a percentage of the money at risk. Good: positive. Bad: negative. Example: turn-of-month made +0.499% per event gross (file 17).

**net %** - gross minus trading costs. Net is the number you would actually see in your account, before taxes.

**the cost card** - what a round trip really costs, verified on 2026-09-17 against the live charge sheets and implemented in `costs.py`. At the discount broker or Shoonya, where brokerage is zero: index futures 0.057% of contract value, an option leg 0.24% of the premium, equity intraday 0.035%, equity delivery 0.222%. Nearly all of it is statutory and the same at every broker, so switching brokers moves a futures round trip by half a basis point. For planning, use the pessimistic card, which adds a full bid-ask spread and a margin for error: **0.07% of value for futures, 0.6% of premium for an option leg, 0.05% equity intraday, 0.25% equity delivery.** Every report gives after-cost figures only, at this one cost. There is no gross column and no second cost level anywhere. The full history of an earlier, higher cost assumption and what it changed is recorded in NOTES.md, not in the reports.

**net + carry %** - net minus the cost of holding a futures contract instead of the index itself. A futures price sits above the spot price by roughly the interest rate for the days held (6.5% a year here). Holding 7 calendar days costs about 0.13%. Example: turn-of-month +0.399% net becomes +0.266% after carry.

**base rate** - what happens on an ordinary day, with no condition applied. Every conditional number must be compared to it. If they match, the condition told you nothing. Example: gap UP happens on 49.6% of all days; after a DN/UP day it happens 53.1% of the time, a move of 3.5 points.

**edge (percentage points)** - a conditional probability minus the base rate. "Points" because it is a difference between two percentages. Example: 53.1% minus 49.6% is an edge of 3.5 points.

**in-sample / TRAIN** - the data used to find or fit the rule. Any number measured here is flattering, because the rule was chosen while looking at this data.

**out-of-sample / TEST / holdout / forward** - data the rule never saw while it was being chosen. Only these numbers count as evidence. Example: the straddle case was 89.7% in-sample and 64.3% out-of-sample (file 11).

**n / count** - how many trades, days or events the number rests on. Under about 50 the number is an anecdote, not a probability.

**hit rate, written k/n** - k times it worked out of n tries. Example: 73/136 (53.7%) means 73 of the 136 turn-of-month events were positive.

**mean** - the average. Add up all the results and divide by how many. Sensitive to a few huge days.

**median** - the middle result when sorted. Half the results are above it, half below. Not moved by huge days. If mean and median differ a lot, a few big days are doing the work.

**sigma / standard deviation (std)** - how spread out the results are around the mean. A rule with mean +0.4% and sigma 2.2% has single events that routinely land anywhere from -2% to +3%. Bigger sigma means a noisier rule.

**SE of the mean (standard error)** - how much the average itself would wobble if you re-ran history with different luck. It equals sigma divided by the square root of n. Example: sigma 2.20% over 136 events gives SE 0.19%; the mean +0.399% is about twice that.

**t-stat** - the mean divided by its SE: how many "luck wobbles" the average is away from zero. Above 2 means luck alone would rarely produce it. Below 1 means it is indistinguishable from nothing. Example: turn-of-month t = 2.11.

**p-value (two-sided)** - the chance that pure luck would give a result at least this far from zero, in either direction. 0.05 means 1 in 20. Smaller is better. Example: p = 0.037 means luck would produce a turn-of-month result this strong about 1 time in 27.

**bootstrap** - re-drawing fake histories from the real data thousands of times to see what luck produces. The p-value from it is the share of fake histories that beat the real result. Example: 37 of 2,000 fake histories beat the real turn-of-month mean, p = 0.0185.

**block bootstrap** - a bootstrap that re-draws whole chunks (here 20 days) instead of single days, so that streaks of volatile days stay together. Harder to beat than the plain version, and the fairer bar for market data.

**noise bar / step-12 bar** - the best edge that a search over many cases finds on data with no memory in it at all. On this project's daily search it is 17.4 points (plain) and 24.3 points (block). Any real edge below the bar is what searching produces on nothing.

**Wilson 95% low** - the lower end of the range a probability could reasonably be in, given n. A row showing 70% on 10 days has a Wilson low near 40%; the same 70% on 500 days has a low near 66%. Ranking by it punishes small samples.

**FLAT band** - moves smaller than a chosen size count as "no move". Gap: within 0.15% either way. Session and day: within 0.25%. These are choices, not facts.

**gap** - open today against yesterday's close: what happened overnight. **session** - close today against open today: what happened during the day. **day** - close against yesterday's close: both together.

**log-loss** - a score for probability forecasts. Lower is better. Forecasting three equally likely bands scores 1.0986 (that is ln 3). A forecast that beats 1.0986 knows something; one that scores above it is worse than guessing. **Brier** is a similar score using squared errors; also lower is better.

**calibration** - when a forecast says 60%, does the thing happen about 60% of the time? A table of predicted band against realised band checks this.

**drawdown** - the largest fall from a peak to a later trough in the running total. Tells you the worst stretch you would have had to sit through.

**walk-forward** - fit the model only on the past, predict the next period, move forward, refit. Never lets the model see the day it is predicting.

**stationary** - the market's behaviour is the same over time. Non-stationary means it changes. Most of the arguments about "which window to use" are arguments about this.

**Spearman rank correlation** - how similarly two lists are ordered, from -1 (opposite order) to +1 (same order). Used in file 31 to ask whether the rules that ranked best in one window also ranked best in the next.

**variance risk premium** - options are usually priced for slightly more movement than then happens. Selling them collects that difference on average, and loses badly on the rare huge day. Example: NIFTY 2024-26, priced 0.726% a day of movement, realised 0.619% (file 30).

**HMM (hidden Markov model)** - a model that assumes the market is in one of a few hidden states (calm, wild) that you cannot see directly, each producing returns of a different size, and that it switches between them with some stickiness. You infer today's state from the returns you can see.
