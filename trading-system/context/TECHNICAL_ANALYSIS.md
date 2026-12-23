---
name: TECHNICAL_ANALYSIS
description: Indicators, formulas, how they interact, and what the skills do and do not compute
---

# Technical analysis

Authority level: 4 (knowledge). Definitions are T1 (mathematical facts).
Statements about usefulness are T2 or T3 and say so. Indicators describe
price and volume; they do not add information about the future that price
and volume do not already contain.

## Principles

1. Use the fewest indicators that answer a specific question.
2. Indicators derived from the same price series are not independent
   confirmations. RSI, MACD and EMA slope are all functions of closes.
3. Price at a level plus volume plus context (market regime, catalyst) is a
   better story than any one oscillator reading.
4. Only closed bars. A forming bar can reverse completely before it closes.
5. State the timeframe. A signal on a 1-minute bar and on a daily bar are
   different statements.
6. Parameters (14, 12/26/9, 20) are conventions, not discoveries. Changing
   them to fit history is overfitting.

## Indicators

| indicator | definition | what it answers | main limits |
| --- | --- | --- | --- |
| VWAP | cumulative(typical price x volume) / cumulative volume since the session open; typical price = (high + low + close) / 3. Resets daily. | Where the day's volume-weighted average price sits; buyers above vs. sellers below on average | Early in the day it moves little and is dominated by the opening auction; it is a lagging average. Not computed by any pack skill. |
| EMA | `EMA_t = alpha x close_t + (1 - alpha) x EMA_(t-1)`, `alpha = 2 / (N + 1)` | Smoothed trend direction, with more weight on recent bars | Lags; in chop it whipsaws. The scanner uses a simple 20-day average, not an EMA. |
| ATR | True range `TR = max(high - low, abs(high - prev close), abs(low - prev close))`; ATR(14) is the 14-period average (Wilder smoothing). | Typical bar size: scale stops, targets and size to it | A volatility measure, not direction. `/trader-exit` computes ATR(14) as a plain average of the last 14 true ranges (not Wilder smoothing) on the session's bars for `--stop atr:K`, so a chart's Wilder ATR can differ. |
| RSI | Wilder RSI(14) = 100 - 100 / (1 + RS), RS = average gain / average loss over 14 periods | Momentum extremes within the recent window | In a strong trend RSI can stay overbought or oversold for long; "RSI under 30" is not a buy signal. The scanner uses RSI(14) on daily closes only. |
| MACD | MACD line = EMA(12) - EMA(26); signal = EMA(9) of the MACD line; histogram = MACD - signal | Change in trend momentum | A transformation of two EMAs. Lagging, noisy in ranges. Not computed by any pack skill. |
| Volume and relative volume | Volume divided by typical volume at the same time of day | Whether participation is unusual | Needs several days of intraday history; the entry skill compares the trigger bar to the range bars' average (`--min-volume-x`), which is a narrower measure. |
| Opening range | High and low of the first N minutes (15 by default) | A reference zone for the day | Sensitive to N and to the opening auction bar. |

## Support, resistance, and levels

- Candidates: prior day high, low and close; overnight (pre-market) high and
  low; opening range high and low; VWAP; round numbers; multi-day highs and
  lows (the scanner's 20-day closing high); gap edges.
- A level matters more when several sources agree (confluence) and when
  price has reacted to it before. How much more is T2 at best.
- A level is a zone, not a line. A close above the level, not a wick,
  counts as acceptance in the pack's rules.
- Breaks fail often; the expected cost of a false break is the stop.

## Candlestick structures

A candle is a summary of open, high, low, close in one bar. Named patterns
(doji, hammer, engulfing) are vocabulary for what happened in a bar.
Evidence that named patterns predict future moves by themselves is weak
(T3); context, location (at a level), and volume matter more. Do not trade a
pattern name. Useful descriptive reads:

- Long wick against the move: rejection at that price.
- Wide body on high volume at a level: acceptance.
- Close near the high or low of the bar: strength or weakness for that bar.
- Inside bar: contraction, an unresolved state.

## Gap analysis

Measure the gap in percent and in ATRs. Attach the cause (earnings, news,
market, none known). Compare pre-market volume. A gap with no known cause is
a warning, not an opportunity. The first 15 minutes decide whether the gap
holds, extends, or fades; the opening range is the natural measure.

## How the concepts interact

Instead of asking "what does RSI say", ask a chain of questions in order:

1. **Regime:** is the index trending or ranging today? (Decides if
   breakouts are more or less credible.)
2. **Location:** where is price relative to the key levels and VWAP?
3. **Participation:** is relative volume higher, same, or lower than normal?
   Does it increase on the move and fade on the pullback?
4. **Volatility fit:** is the stop distance larger than normal noise (about a
   fraction of ATR) yet small enough to size properly? A stop inside noise
   is hit by noise; a stop too wide makes the position small and the payoff
   poor.
5. **Momentum context:** is the move already extended in ATRs? Chasing an
   extended move gives a bad stop location.
6. **Catalyst:** is the move news-driven (can gap) or flow-driven?

Examples of interaction:

- A breakout (level) on weak volume in a choppy regime near the middle of the
  day is lower quality than the same breakout on strong relative volume in a
  trending morning; the level is identical, the setup is not.
- RSI under 30 plus a falling index plus bad news is a falling knife; RSI
  under 30 plus index stabilising plus volume capitulation is a candidate
  bounce (still unvalidated).
- Price above VWAP, rising EMA, and rising volume is one statement (strong
  trend) said three ways, not three confirmations.
- ATR sets the scale for everything: stop distance, target distance, size.

## What the pack computes (verified)

| item | where |
| --- | --- |
| Opening range (15 min default) | entry, scanner (orb), exit |
| RSI(14) Wilder on daily closes | scanner |
| 20-day closing high, 20-day simple average | scanner |
| ATR(14) on the session's bars | exit (`--stop atr:K`) |
| Relative volume of trigger bar vs. range bars | entry (`--min-volume-x`) |
| VWAP, EMA, MACD, relative strength, volume profile, gap statistics | **not computed by any skill** |

If Claude needs an indicator the pack lacks, it either asks the user for
numbers from their charting platform, or computes it explicitly from fetched
bars and says that it did so, with the formula. It never states an indicator
value from memory.

## Misuse list

- Treating an oversold reading as a buy signal.
- Counting correlated indicators as separate confirmations.
- Tuning parameters until history looks good.
- Drawing a level after seeing the move.
- Ignoring the timeframe.
- Quoting an indicator value that was not computed in this session.
