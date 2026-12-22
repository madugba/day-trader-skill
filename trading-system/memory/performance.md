---
name: performance
description: Performance statistics computed from recorded trades only, with sample sizes
---

# Performance

Status: NO DATA. Zero recorded trades. Every figure below stays blank until
it can be computed from `trading_journal.md`. Do not fill with estimates,
backtests, or other people's results. Backtest and simulation results belong
in `strategy_experiments.md`, labelled as such.

Recomputed after each trading day. Show the sample size next to each number.
Below 30 trades, write "too few to conclude" beside the number. Paper and
live are reported separately.

## Formulas

- Win rate = winners / total closed trades.
- Average winner = mean P&L of winners. Average loser = mean P&L of losers
  (a negative number).
- Profit factor = gross profit / gross loss (absolute). Undefined with no
  losers.
- Expectancy (per trade) = total P&L / number of closed trades (break-even
  trades count in the denominator). Also reported in R using planned risk
  per trade.
- Maximum drawdown = largest peak-to-trough fall of the cumulative P&L
  series, in currency and as a percent of the starting budget.
- Costs: P&L is stated net of commissions and fees where known; otherwise say
  "gross" and say why.

## Totals (paper)

| metric | value | n |
| --- | --- | --- |
| Closed trades | n/a | 0 |
| Win rate | n/a | 0 |
| Average winner | n/a | 0 |
| Average loser | n/a | 0 |
| Profit factor | n/a | 0 |
| Expectancy per trade | n/a | 0 |
| Expectancy in R | n/a | 0 |
| Maximum drawdown | n/a | 0 |
| Planned vs. actual loss on stopped trades (mean slippage) | n/a | 0 |

## Totals (live)

Same table. Empty. Live trading is off by default.

## By strategy

| strategy | n | win rate | expectancy (R) | note |
| --- | --- | --- | --- | --- |
| (none) | 0 | n/a | n/a | |

## By market regime

| regime | n | win rate | expectancy (R) | note |
| --- | --- | --- | --- | --- |
| (none) | 0 | n/a | n/a | |

## By time of day (ET)

| window | n | win rate | expectancy (R) |
| --- | --- | --- | --- |
| 9:45 to 10:30 | 0 | n/a | n/a |
| 10:30 to 11:30 | 0 | n/a | n/a |
| 11:30 to 14:00 | 0 | n/a | n/a |
| 14:00 to 15:30 | 0 | n/a | n/a |

## Process adherence

| metric | value | n |
| --- | --- | --- |
| Trades with every pipeline stage completed | n/a | 0 |
| Trades that hit the planned stop exactly | n/a | 0 |
| Days that hit a daily limit | n/a | 0 |
