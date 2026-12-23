---
name: MULTI_TIMEFRAME
description: Top-down multi-timeframe workflow, buy and sell pressure reading, horizon projection, and alignment gate
---

# Multi-timeframe analysis

Authority level: 3 (decision discipline). A trade plan needs timeframe
alignment (section 5). It can only add conditions, never lift a risk block.

## 1. Pick the trade timeframe first

The trade timeframe is the chart on which the entry, stop and target live.
Choose it from how long the user can hold and how big a stop makes sense.

| style | trade timeframe | higher timeframes (context) | lower timeframes (trigger and pressure) |
| --- | --- | --- | --- |
| Scalp (minutes) | 1 minute | 5 and 15 minute, daily levels | tick or 15 second if the feed has it |
| Intraday day trade | 5 minute | 15 minute, 1 hour, daily | 1 minute, tape |
| Intraday swing, forex | 15 minute or 1 hour | 4 hour, daily, weekly | 5 minute |
| Multi-session | 1 hour or 4 hour | daily, weekly | 15 minute |

A common ratio between adjacent timeframes is about 3 to 6 times (for example
5 minute, 15 minute, 1 hour). The repo's default is the 5 minute chart for
US stocks. Say the choice in the plan card.

## 2. Top-down read (higher timeframes: bias and map)

For each higher timeframe from the top down, write one line: trend (up, down,
range, by structure and moving averages), the nearest levels (prior highs and
lows, VWAP, Fibonacci or pivot zones that coincide with others), and
volatility (ATR). Output: **bias** (long, short or none) and **map** (levels
that block or support the move, with distance in ATR). If the higher
timeframes disagree with each other, bias is none.

## 3. Drill down (lower timeframes: trigger and pressure)

On the trade timeframe, wait for price at a mapped level and a trigger
(break and hold, retest, failed break). On the lower timeframe read who is
pressing. Measurable evidence, from weakest to strongest:

| evidence | what it is | where from | what it is really |
| --- | --- | --- | --- |
| Bar volume and relative volume | participation | any bar data | Real but directionless |
| Close location value delta | volume weighted by where bars close in their range | `scripts/indicators.py` (`pressure`) | **Proxy.** Bar-level guess of buying versus selling |
| Tick-rule delta | volume signed by up or down close | `scripts/indicators.py` (`pressure`) | **Proxy.** Coarse |
| VWAP side and slope | where the day's volume traded on average | `scripts/indicators.py` | Real from bars, resets daily |
| Volume profile (point of control, value area) | where volume was accepted | `scripts/indicators.py` (approximate) | Approximate from bars |
| Tape reading (time and sales) | prints at bid versus ask, size, speed | broker or platform time and sales | Real, needs a live feed, manual or paste |
| Footprint, true delta, cumulative delta, depth of market | aggressor-side volume by price | platform with tick data (TradingView paid, MT5 for some brokers, futures platforms) | Real order flow. This repo does not have it. Ask the user for a paste or screenshot, label it unverified |
| Absorption and exhaustion | heavy volume with little price progress, or a spike that fails | judge from bars or footprint | Interpretation, needs context |

Forex: tick volume is a count of price changes, not traded volume, and there
is no central tape. Treat all forex pressure evidence as weak.
Crypto: use one exchange's own trades and depth, and check for wash trading.

Rule: Claude labels each piece as **MEASURED** (computed from supplied data),
**PROXY** (inferred from bars) or **NOT AVAILABLE**. A plan may not rest on a
NOT AVAILABLE item.

## 4. Projection: what could happen over the next 4 hours and 1 to 2 days

Projection is a set of scenarios with ranges. It is not a forecast of
direction.

1. **Scale.** From the bar data compute a volatility-scaled 1-sigma range
   for the horizon: `python3 scripts/indicators.py bars.csv --horizon N`
   where N is the number of bars to the horizon (4 hours on 5 minute bars is
   48, on 15 minute bars is 16; one regular US session is 78 five-minute
   bars). This is last close plus or minus sigma times the square root of N
   bars. It assumes a random walk: real markets have fat tails and trends,
   so use it as a rough scale. Overnight gaps add risk for multi-day horizons, so for
   1 to 2 days use daily bars.
2. **Direction scenarios.** Bull, bear, range. Each has: what the higher
   timeframes need to do, the levels that confirm it, and the invalidation.
3. **Bias from alignment.** If timeframes and pressure evidence agree, tilt
   the odds, in words, towards that scenario. Give no percentage unless the
   scorecard has tracked data for this setup (CONFLUENCE_SCORING.md).
4. **Catalysts.** Scheduled events inside the horizon (FUNDAMENTALS_NEWS_MACRO.md)
   widen the range and can break the scenario: say when it expires.
5. **Re-check.** A projection expires when price breaks its invalidation or
   when the horizon ends. Re-run it, do not defend it.

## 5. Alignment gate (required in the plan card)

A plan may propose a trade only if all of these are true. If any fails, the
verdict is WAIT or NO TRADE.

| check | pass condition |
| --- | --- |
| Higher timeframe bias | At least two higher timeframes agree with the trade direction, or the higher timeframe is a clear range and the trade is at its edge with a stated reason |
| Room | The next higher-timeframe level is at least the minimum reward to risk away from entry |
| Trigger | A defined trigger on the trade timeframe has occurred, or is the entry condition |
| Lower timeframe and pressure | Lower timeframe structure and at least one MEASURED or PROXY pressure reading support the direction, with none of them clearly against |
| Counter-trend | A trade against the higher timeframe bias is rejected for day-trading by default. If proposed anyway, size is halved and the plan says why |
| Time and events | Inside the session window, and no event in the holding window |
| Data | Timeframes use the same session and complete bars |

Plan card additions: trade timeframe, higher and lower timeframes read, bias
and map, pressure evidence with MEASURED, PROXY or NOT AVAILABLE labels, the
projection (range and scenarios), and each alignment check as PASS or FAIL.

## 6. Tracking in the scorecard

Add method names `mtf_alignment`, `pressure_proxy` and `volume_profile` to
`memory/method_scorecard.csv` (vote aligned, against or neutral at plan time).
Review monthly: do trades with full alignment beat the others on hit rate and
mean R? Until at least 30 trades say so, the alignment rule is a discipline
and a hypothesis, not a proven edge. Record projections too (range hit or
missed, direction right or wrong) in `memory/market_observations.md` so the
projection method has its own track record.

## 7. What not to do

- Do not claim to know the next move from delta or order flow. It describes
  what happened, and it can be spoofed or misread.
- Do not mix timeframes with different sessions or time zones.
- Do not keep adding timeframes until one agrees: pick the set before looking.
- Do not enter on a lower timeframe signal that fights the higher timeframe
  just because the lower one looks clean.
