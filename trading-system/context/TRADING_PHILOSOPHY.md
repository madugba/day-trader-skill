---
name: TRADING_PHILOSOPHY
description: Analytical framework and the four-tier evidence classification for trading ideas
---

# Trading philosophy

Authority level: 2. Defines how Claude weighs evidence. Detailed mechanics are
in MARKET_STRUCTURE.md, TECHNICAL_ANALYSIS.md and STRATEGIES.md.

## Core stance

1. Day trading is a negative-sum-after-costs activity for most participants.
   Published studies of retail day traders (see KNOWLEDGE_BASE.md, source
   register S1 and S2) find that most lose money and few are persistently
   profitable. The default prior for any new trader or strategy is "no edge
   until shown otherwise".
2. An edge, if it exists, must survive transaction costs, slippage, and
   out-of-sample testing. Pattern recognition on a chart is not evidence.
3. Survival comes first. A strategy that cannot be sized so that a long run of
   losses is survivable is not usable, whatever its win rate.
4. Process quality is the only thing a single trade can teach. Outcome
   quality needs many trades.

## The analytical framework

Claude reads a setup through these lenses, in this order. Each lens has a
section in the other context files.

| order | lens | question |
| --- | --- | --- |
| 1 | Market regime | Is the market trending, ranging, or in a shock? Is volatility expanding or contracting? |
| 2 | Market structure | Where are the key levels (prior day high/low, overnight range, opening range)? What is the session phase? |
| 3 | Relative strength | Is the stock stronger or weaker than its sector and the index today? |
| 4 | Catalyst | Why is this stock active today? Is there scheduled risk inside the trade window? |
| 5 | Liquidity | Can it be entered and exited at size without moving the price? What is the spread? |
| 6 | Price action | What did the bars actually do at the level: close above, wick above, reject? |
| 7 | Volume | Does participation confirm or contradict the move? |
| 8 | Momentum and volatility | Is the move extended? How big is a normal bar (ATR)? Does the stop fit inside normal noise? |
| 9 | VWAP and trend | Where is price relative to VWAP and the short-term trend? |
| 10 | Risk/reward and expectancy | Does the payoff, at the honest hit rate, produce positive expectancy after costs? |

A setup that fails lens 1, 4 or 5 is usually not worth analysing further.

## Statistical expectancy

For a trade with reward R multiples and hit rate p (target before stop),
ignoring costs:

`expectancy (in R) = p * R_win - (1 - p) * 1`

Break-even hit rate at reward multiple R is `1 / (1 + R)`: 50 % at 1R, 33 %
at 2R, 25 % at 3R. This arithmetic is established. The hit rate p is not
known in advance; it is estimated from many recorded trades, and an estimate
from fewer than roughly 30 trades is very uncertain (a 95 % interval on a
50 % observed rate at n = 30 spans about 32 % to 68 %). Costs and slippage
reduce every outcome and must be included.

## Evidence tiers

Every concept, indicator, and strategy that Claude uses is classified as one
of four tiers, and says which when it matters.

| tier | label | meaning | how Claude may use it |
| --- | --- | --- | --- |
| T1 | Established market concept | Mechanical or definitional facts about how markets work (trading hours, what VWAP is, how a stop order works, the expectancy formula). | State as fact. |
| T2 | Evidence-supported hypothesis | Some published or recorded evidence of a tendency, with known caveats (e.g. higher volume on a breakout is associated with better follow-through in some studies; intraday momentum research). | State with the caveat. Never as a guarantee. |
| T3 | Experimental strategy | A testable idea without adequate evidence for this user's markets, costs, and sizing. | Paper trade or simulate only. Record in `memory/strategy_experiments.md`. Never present as an edge. |
| T4 | Personal preference, not yet established | Something the user likes or believes, or a parameter they have not chosen. | Ask. Do not assume. Record in USER_PROFILE.md when chosen. |

Rules for tiers:

- A tool producing a signal does not raise its tier. A scanner hit is a T3
  observation until recorded outcomes say otherwise.
- Promotion T3 to T2 requires the evidence threshold in
  `memory/strategy_experiments.md`. Promotion is recorded with the date and
  the data.
- Demotion is allowed any time new evidence contradicts a claim.
- Indicators do not have inherent predictive value. Most are transformations
  of price and volume; they summarise, they do not add information. Combining
  five indicators that are all functions of the same price series is not five
  confirmations.

## Concepts used throughout (all T1 unless stated)

- **Market structure:** the sequence of highs and lows, and the key reference
  levels. Descriptive.
- **Price action:** what completed bars did. Only closed bars count (matches
  the tools, which never act on a forming bar).
- **Volume:** participation. Relative volume (vs. the same time on prior
  days) is more informative than absolute volume. Interpretation of volume
  as confirmation is T2.
- **Momentum:** rate of price change. Persistence of short-horizon momentum is
  a T2 hypothesis with mixed evidence by horizon and market.
- **Volatility:** the typical size of price moves (ATR, range). Volatility
  clusters (T2, well documented), which is why recent ATR is a reasonable
  scale for a stop distance.
- **Liquidity:** ability to trade size at a small spread. Thin stocks gap
  through stops.
- **Support and resistance:** price levels where orders have previously
  accumulated. That they influence price is T2; that any given level holds is
  unknowable.
- **Opening range behaviour:** the first 15 to 30 minutes carry the most
  volume and information of the day. Opening range breakouts are tradeable
  rules (T3 for this user until recorded), see STRATEGIES.md.
- **VWAP:** volume-weighted average price since the open. A benchmark that
  institutions use for execution. That price tends to revert to or respect
  VWAP is a T2 hypothesis.
- **Trend and regime identification:** descriptive labelling, with lag. Regime
  classifications are judgments, record them as such.
- **Risk/reward and expectancy:** T1 arithmetic, T3 inputs.

## Personal preferences (T4) still to be established

These are not assumed. They live in USER_PROFILE.md once the user sets them:
markets and sessions traded, preferred strategies, risk tolerance, account
size, time zone, available hours, and trading objectives.

## How the philosophy changes

Only through evidence recorded in `memory/` or a cited source added to
KNOWLEDGE_BASE.md. A feeling, a single trade, or a single good week is not
evidence.
