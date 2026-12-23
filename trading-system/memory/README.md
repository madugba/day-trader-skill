---
name: memory README
description: How the persistent memory files work, who may write them, and the update protocol
---

# Memory

Persistent, evidence-based records that make the system better over time
without making it overconfident. Authority level: 5 for anything
experimental, otherwise these files are records, not rules. They never
override `context/`.

## Files

| file | holds | written from |
| --- | --- | --- |
| `trading_journal.md` | one entry per trade (and the day's plan) | broker fills, plan, user |
| `lessons_learned.md` | recurring mistakes and insights | journal reviews |
| `performance.md` | statistics from recorded trades only | `trading_journal.md` |
| `market_observations.md` | dated observations of regimes and behaviour | the day's notes |
| `strategy_experiments.md` | registered hypotheses and results | research, simulations |
| `decision_history.md` | changes to rules, settings, strategy status | any change |
| `fx_demo_log.csv` | one row per closed forex trade (demo or live, column `mode`): lots, prices, spread, swap, commission, P&L in EUR, R, alignment, session. Header only until the first real demo trade. Real fills only | the MT5 history, the plan card |
| `method_scorecard.csv` | one row per closed trade and analysis method: its vote and the outcome; summarised by `scripts/scorecard.py` | the journal, at review time |

## Rules for memory

1. **Real records only.** Never write a trade, fill, price, statistic, or
   backtest result that did not come from the broker's records, a tool run
   in that session (cite the command and seed), or the user. Unknown fields
   are `n/a`. Do not backfill with guesses.
2. **Paper and live are labelled.** Every trade entry says PAPER or LIVE. Paper
   and live statistics are never mixed without saying so.
3. **No false confidence.** Statistics show the sample size next to every
   number. Under 30 trades, a statistic is labelled "too few to conclude".
4. **Append, do not rewrite history.** Corrections are new lines that
   reference the entry they correct.
5. **No secrets.** No API keys, account numbers, or credentials.
6. **One fact, one home.** A number lives in one file; other files link to
   it.
7. **The user owns this data.** The repository ships empty templates. Once
   real trades are recorded, the memory files are tracked by git like any
   other file; if the user does not want their journal committed or pushed,
   they should keep it in a private copy or add the files to `.gitignore`.

## Update protocol (after a trade or a day)

Run in this order, because later files depend on earlier ones:

1. `trading_journal.md`: the trade entry, from actual fills. Mark unknowns
   `n/a`.
2. `lessons_learned.md`: add or reinforce a lesson with the journal entry
   dates as evidence. A lesson needs at least one concrete example.
3. `performance.md`: recompute from the journal. Show the formulas used and
   the sample size. Do not edit by hand to "round up".
4. `market_observations.md`: one dated line or short entry.
5. `strategy_experiments.md`: only if the day produced or tested a
   registered hypothesis.
6. `decision_history.md`: only if a rule, setting, or status changed.

Never edit `context/` from a single trade. Promotions and rule changes go
through the process in `context/README.md`.

## Session start

Read, at minimum: `lessons_learned.md`, the last five entries of
`trading_journal.md`, and the header of `performance.md`.
