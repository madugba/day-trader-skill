---
name: strategy_experiments
description: Registered strategy hypotheses, results, and the evidence thresholds for promotion
---

# Strategy experiments

Status: no experiments completed. Every strategy in `context/STRATEGIES.md`
is UNVALIDATED. This file is the only route to change that.

## Evidence threshold for promotion

A strategy may move UNVALIDATED to EVIDENCE-SUPPORTED only if all hold:

1. The hypothesis, entry, exit, and stop were registered here BEFORE results
   were examined.
2. Sample of at least 100 trades or simulated trades, after costs.
3. Costs and slippage assumptions stated and conservative; a stop fill worse
   than planned is modelled, not assumed away.
4. An out-of-sample portion not used to design or tune the rules.
5. Positive expectancy, with the uncertainty (confidence interval or a
   bootstrap range) reported; if the interval includes zero, say so and
   do not promote.
6. Results stable across at least two market regimes (or a statement that
   they are not).
7. No look-ahead, survivorship, or data-snooping problems found (list what
   was checked).

EVIDENCE-SUPPORTED to ESTABLISHED additionally requires the user's own
recorded trades (paper counts, labelled) to agree, over the same minimum
sample. Demotion at any time if new evidence contradicts.

These thresholds can be tightened by the user, never loosened by Claude.

## Registration template

```
### EXP-NNN  <name>   status: REGISTERED | RUNNING | COMPLETE | REJECTED | PROMOTED
- Registered on (date):
- Hypothesis (why it should work, what it predicts):
- Entry definition (exact):
- Exit and stop definition (exact):
- Instruments and sessions:
- Historical sample size (trades) and backtesting period:
- Data source and its limits:
- Transaction costs assumed:
- Slippage assumptions:
- In-sample results (what was tuned, if anything):
- Out-of-sample results:
- Regime breakdown:
- Limitations and known biases:
- Validation status and the evidence for it:
- Tool runs used (commands, seeds, dates):
```

## Starting hypotheses worth registering (NOT started, NOT results)

- H1: ORB long with the pack's default rule (15-minute range, first 5-minute
  close above the high, midpoint stop) has positive expectancy after costs
  on the user's chosen watchlist. Test: paper journal plus the Time Machine
  history, with a fixed rule set.
- H2: Adding a relative-volume filter at the trigger (`--min-volume-x`)
  improves expectancy of H1. Test: pre-specify one or two thresholds; do not
  grid-search.
- H3: Skipping entries when the index is range-bound improves H1. Needs a
  regime label recorded before the trade.

## Experiments

(none yet)
