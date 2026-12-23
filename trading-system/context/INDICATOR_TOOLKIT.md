---
name: INDICATOR_TOOLKIT
description: How to compute or read every analysis tool: indicators script, platform tools, and checks on the values
---

# Indicator toolkit

Authority level: 4. Closes the gaps from the audit: no VWAP, EMA, MACD or
volume profile existed. `scripts/indicators.py` now computes them from bars.

## Compute from bars

```
python3 scripts/indicators.py bars.csv --ema 9,21 --sma 20,50 --fib-window 60 --json
```

Input: a CSV with columns time, open, high, low, close, volume, oldest first.
Get bars from `/trader-entry` data, a broker export, or a data tool, and say
the source and time. The script reads a file only, and prints null for an
indicator without enough bars.

| tool | what the script returns | definition (so it can be checked) |
| --- | --- | --- |
| VWAP | latest value, resets each calendar day when the time column is present | cumulative typical price times volume divided by cumulative volume, typical price = (H+L+C)/3 |
| EMA, SMA | latest values for chosen periods | EMA alpha 2/(N+1), seeded with the SMA of the first N closes |
| RSI(14) | latest | Wilder smoothing |
| MACD(12,26,9) | line, signal, histogram | EMA12 minus EMA26, signal EMA9 of the line |
| ATR(14) | latest | Wilder smoothing, seeded with the mean of the first 14 true ranges. `/trader-exit` uses a plain average so values differ slightly |
| Bollinger(20,2) | middle, upper, lower | SMA20 plus or minus 2 population standard deviations |
| Ichimoku (9, 26, 52) | tenkan, kijun, senkou A and B raw values, chikou | midpoints of the highest high and lowest low over each window. Cloud is plotted 26 bars ahead on charts |
| Pivot points | in code (`pivots`) | classic: P=(H+L+C)/3, R1=2P-L, S1=2P-H, R2=P+(H-L), S2=P-(H-L) from the prior period |
| Fibonacci | retracements 0.236 to 0.786 and extensions 1.0 to 2.0 for a swing | up swing: level = high - r x (high - low). Extension e = low + e x (high - low). Mirrored for a down swing |
| Pressure proxies | cumulative close-location delta and tick-rule delta, as bar-level proxies | Not true order flow: see MULTI_TIMEFRAME.md |
| Resample and horizon | `--resample K` builds a higher timeframe from K-bar groups, `--horizon N` prints a volatility-scaled 1-sigma range | Scale only, no direction |
| Volume profile | point of control and 70% value area | bar volume assigned to the bin of its typical price: an approximation, not tick data |

Fibonacci: the script picks the swing from the last N bars. The persona must
look at the structure, choose the swing that matters, say which one, and use
Fibonacci levels only where they coincide with other levels. Evidence for
Fibonacci levels is thin (see `research/KNOWLEDGE_SOURCES.md`).

## Tools on trading platforms (use them, then cross-check)

TradingView, MT5, cTrader and broker platforms provide: drawing tools
(Fibonacci retracement and extension, trend lines, channels, Gann, pitchfork),
standard indicators, volume profile and session profile, footprint and
delta (on supported feeds), market depth, multi-timeframe views, alerts, a
strategy tester and a screener. Claude cannot see a platform's chart unless
the user supplies a screenshot or the data. Rules:

1. Prefer to compute from data. A value read from a screenshot is T4 and must
   be confirmed against the data.
2. Platform parameters differ (Wilder versus simple smoothing, session
   definitions, data feed, timezone). State the settings used.
3. For TradingView, the official MCP and the terms limits are in
   `research/tooling/TRADINGVIEW.md`: use it for personal analysis only, and do
   not store its data.
4. Where an MCP server exposes platform data (see
   `research/tooling/TOOL_SHORTLIST.md`), use read-only tools first.
5. Platform strategy testers are for hypotheses. Apply the backtest hygiene
   in ANALYSIS_ANY_DATA.md and record in `research/backtesting/`.

## Checks before trusting a number

- Does the last value match the platform or a second source within rounding?
- Is the last bar complete? Indicators on a forming bar change.
- Enough bars for warm-up (EMA, MACD, ATR need 50 or more to settle).
- The time zone and session of the bars match the plan.
- Never state an indicator value without computing it or citing a source.
