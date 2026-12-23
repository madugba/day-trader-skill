---
name: METHODS_CATALOG
description: Catalog of analysis methods by family: what each reads, how to get it, limits, and evidence status
---

# Methods catalog

Authority level: 4 (knowledge), extensible. Every method here is
UNVALIDATED until `memory/method_scorecard.csv` shows a measured record (see
CONFLUENCE_SCORING.md). Describing a method is not evidence that it works.
Add a method by adding a row and, once used, tracking it in the scorecard.

Columns: **Get it** says how to compute or read it. `ind` means
`scripts/indicators.py` computes it from bars. `skill` means a `trader-*` skill.
`platform` means the platform's chart tool (TradingView, MT5, cTrader and so
on). `judge` means Claude reads it from the bars and states the levels it used.

## Family 1: trend

| method | reads | get it | main limits |
| --- | --- | --- | --- |
| Market structure (higher highs and lows) | direction by swing points | judge | Subjective swing choice: state it |
| Moving averages (SMA, EMA 9, 21, 50, 200) | trend, dynamic support | ind, platform | Lag, whipsaw in ranges |
| Ichimoku | trend, momentum and levels in one | ind, platform | Built for daily charts, many parameters |
| ADX / directional movement | trend strength | platform, judge | Lagging, says nothing of direction alone |
| Anchored VWAP, session VWAP | average price of participants | ind, platform | Needs real volume (not forex tick volume) |

## Family 2: momentum

| method | reads | get it | main limits |
| --- | --- | --- | --- |
| RSI | momentum extremes, divergence | ind, skill (scanner) | Stays extreme in trends |
| MACD | momentum change | ind, platform | Two EMAs in disguise |
| Stochastic, rate of change | short momentum | platform | Noisy |
| Divergence (price versus oscillator) | momentum fading | judge | Often early |

## Family 3: structure and levels

| method | reads | get it | main limits |
| --- | --- | --- | --- |
| Support and resistance | prior turning points | judge | Draw few, say why |
| Prior day, week, month highs and lows | where stops and orders sit | judge, skill | Widely watched, so also widely faded |
| Opening range, premarket range | session reference | skill (entry) | Sensitive to N |
| Pivot points | calculated reference levels | ind, platform | Self-fulfilling at best |
| Fibonacci retracement and extension | pullback and projection zones | ind, platform | Weak evidence alone, swing choice is subjective. Use as a zone that coincides with other levels. |
| Round numbers | order clustering | judge | Forex and crypto especially |
| Gaps | unfilled imbalance | skill (scanner), judge | Context dependent |

## Family 4: volume and order flow

| method | reads | get it | main limits |
| --- | --- | --- | --- |
| Relative volume | unusual interest | skill (entry), judge | Needs history by time of day |
| Volume profile (POC, value area) | where volume accepted | ind (approximate), platform | Approximation from bars |
| Market profile / auction theory | value, balance, imbalance, initiative versus responsive activity | platform, judge | Needs TPO charts, steep learning curve |
| Order flow (footprint, delta, CVD, depth) | aggression and absorption | platform with tick data | Needs a data feed this repo lacks. Depth can be spoofed |
| Wyckoff (accumulation, distribution, springs, upthrusts) | phases of supply and demand | judge | Subjective labelling after the fact |
| Time and sales, auction imbalances | real-time flow | broker and exchange feeds | Not available through the free tools |

## Family 5: volatility

| method | reads | get it | main limits |
| --- | --- | --- | --- |
| ATR | typical bar size, stop and target scale | ind, skill (exit) | Not directional |
| Bollinger Bands, Keltner | stretch from mean, squeeze | ind, platform | Bands are not signals |
| Implied volatility, VIX, expected move | market-priced range | platform, data tools | Options data needed |
| Range expansion and contraction | regime change | judge | Needs context |

## Family 6: patterns and waves

| method | reads | get it | main limits |
| --- | --- | --- | --- |
| Candlestick patterns (engulfing, pin bar, inside bar, doji) | single or few bar psychology | judge | Weak alone. Context and location matter |
| Chart patterns (flags, triangles, double top and bottom, head and shoulders) | continuation and reversal structure | judge, platform | Subjective, many false breaks |
| Price action (breakout, retest, failed breakout) | behaviour at levels | judge | Needs discipline in definition |
| Elliott wave | wave counts | judge, platform | Highly subjective: several valid counts. Use only as a scenario, never a primary trigger |
| Harmonic patterns | ratio-based reversal zones | platform | Fitted after the fact, low evidence |

## Family 7: context, sentiment and macro

| method | reads | get it | main limits |
| --- | --- | --- | --- |
| Index, sector, breadth | the tape around the trade | skill, data tools | Can change intraday |
| Catalyst and news | why it moves | skill (news), FUNDAMENTALS_NEWS_MACRO.md | Priced in? |
| Macro calendar and central banks | scheduled risk | calendar tools | Dates change |
| Sentiment: VIX, put/call, funding rates, long/short ratio, fear and greed indexes, positioning reports | crowding | data tools | Contrarian signals are early |
| Short interest, days to cover | squeeze fuel | data tools | Stale data |
| Intermarket (dollar, yields, oil, gold, bitcoin) | cross-asset pressure | data tools | Correlations drift |
| Fundamentals, filings, insider and fund flows | slow drivers | skill (analyst, pelosi) | Not timing tools |

## Per-market emphasis

| market | leans on | cautions |
| --- | --- | --- |
| Stocks | catalyst, relative volume, VWAP, opening range, sector, levels | gaps, halts, thin small caps |
| Forex | sessions, central banks, rate differentials, round numbers, higher timeframe structure, pivots | tick volume only, leverage, spread at rollover |
| Crypto | bitcoin trend, funding and open interest, liquidity by hour, levels, on-chain flows | 24/7 thin weekends, leverage cascades, venue risk |
| Futures | overnight session, data releases, volume profile, rolls | margin, gaps |

## Extending the catalog

1. Add the method under its family with how to get it and its limits.
2. If it needs computing, add it to `scripts/indicators.py` with a test using a
   hand-checked value.
3. Register it as a hypothesis in `memory/strategy_experiments.md`.
4. Track it in `memory/method_scorecard.csv` from the next paper trade.
5. Cite the source in `research/KNOWLEDGE_SOURCES.md` and label evidence tiers.
