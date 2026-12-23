---
name: ANALYSIS_ANY_DATA
description: A repeatable method to turn any market data (any asset, any timeframe) into a trade plan or a no-trade
---

# Analysing a trade from any data

Authority level: 4 (knowledge, method). Works for stocks, forex, crypto and
futures. Market specifics are in MARKET_PLAYBOOKS.md.

## 1. Audit the data first

| check | question |
| --- | --- |
| Source | Where from, and is it official, delayed or unofficial? |
| Time | Timestamp and timezone? Is the last bar complete? |
| Adjustments | Split or dividend adjusted? Contract rolls handled? |
| Volume | Real exchange volume, or tick count (forex, some CFDs)? |
| Gaps | Missing bars, halts, weekend gaps? |
| Sample | How many bars and sessions? Enough for the claim? |
| Survivorship | Does the list exclude delisted or failed names? |

If data fails the audit, say so and lower confidence, or stop. Never fill a
gap with an invented number.

## 2. Top-down read

1. Timeframes: daily for the map (trend, key levels), hourly for the
   structure, 5 minute or 1 minute for the trigger.
2. Trend: higher highs and lows, or the reverse, or range. Say which, and the
   level that would change it.
3. Levels: prior day high and low, premarket high and low, opening range,
   weekly and monthly levels, round numbers, VWAP, major moving averages
   (TECHNICAL_ANALYSIS.md).
4. Volatility: average true range sets sensible stops and targets. A stop
   inside normal noise is a donation.
5. Volume and participation: relative volume, where volume built (profile).
6. Momentum and exhaustion: extended far from VWAP or averages, climactic
   volume, divergence. Descriptive, not predictive.
7. Intermarket: index, sector, dollar, yields, oil, gold, bitcoin as relevant.
8. Catalysts: scheduled and unscheduled (FUNDAMENTALS_NEWS_MACRO.md).

## 3. Scenarios, not predictions

Write three: bull, bear, and chop. For each: what must happen, the price
path, the level that confirms it, and a rough probability as a range labelled
opinion. Probabilities sum to about 100. If the best scenario's edge over the
others is unclear, the answer is no trade.

## 4. Quantify

- Risk per unit: entry minus stop.
- Reward per unit: the nearest realistic target, not the dreamed one.
- Reward to risk, then net of spread, fees and expected slippage.
- Expected value in R: win probability times R won, minus loss probability
  times R lost. State the probability source: a tested win rate with sample
  size, or "opinion, unvalidated". An unvalidated strategy has no edge claim.
- Break-even win rate = 1 / (1 + R).

## 5. Trigger and timing

A good analysis ends with a trigger, not a mood: "buy only on a 5 minute
close above X with relative volume above Y, between 10:00 and 11:30 ET,
cancel if Z trades first". Timing is where Claude adds the most value:
waiting for confirmation and the right session window, and refusing the
low-liquidity or event-heavy window.

## 6. Falsify

State the strongest case against. Check for confirmation bias, recency bias,
a rare event driving the pattern, hindsight in the chart, and whether the same
setup has failed recently in `memory/lessons_learned.md`.

## 7. Output

Fill in the plan card in TRADE_PLAN_WORKFLOW.md. If something critical is
missing, name it and stop that stage.

## Using data the user supplies

Accept CSV, screenshots, broker exports and pasted quotes. Treat screenshots
as unverified (read levels from them, then confirm against data). Compute from
the supplied bars where possible, show the numbers, and flag assumptions.

## Backtest hygiene (when testing an idea on history)

Report sample size, period, costs, slippage and an out-of-sample result, as in
`research/README.md`. Count how many variants were tried. Beware look-ahead
(using a bar's close before it exists), survivorship, and overfitting.
A backtest never becomes a rule by itself.
