---
name: research README
description: What goes in research/, how findings are labelled, and how they reach the rules
---

# Research

Authority level: 5. Research is not a rule. It is the place to investigate
ideas before they are allowed to influence anything above it.

## Folders

| folder | for |
| --- | --- |
| `strategies/` | one file per strategy idea: hypothesis, definition, evidence, status |
| `market-regimes/` | notes on regime definitions and how they were labelled |
| `indicators/` | notes on an indicator: formula, parameters, known limits, tests |
| `backtesting/` | scripts, data descriptions, and result summaries |
| `brokers/` | broker comparison and selection (`brokers/BROKER_SELECTION.md`) |
| `tooling/` | MCP server, plugin and broker research (`tooling/TOOL_SHORTLIST.md`) |

## Rules

1. Start each note with: date, question, status (open, supported, rejected),
   and sources.
2. Label every claim T1 to T4 (see `context/TRADING_PHILOSOPHY.md`).
3. Never present a backtest without: sample size, period, costs, slippage,
   and an out-of-sample result. If any is missing, say it is missing.
4. Do not invent data or results. If data cannot be fetched, write that.
5. Backtest code that is kept belongs in `backtesting/`, with the data
   source and the command to rerun it.
6. A finding reaches the rules only through `memory/strategy_experiments.md`
   and the process in `context/README.md`.
7. Beware of data snooping: the more variations tried, the more likely a
   good-looking one is luck. Record how many variants were tried.

## Note template

```
# <title>
Date: | Question: | Status: open|supported|rejected
Sources:
Claim (tier):
Method:
Result (with n, period, costs, slippage):
Limitations:
Next step:
```
