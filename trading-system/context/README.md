---
name: context README
description: Purpose, file map, authority hierarchy, and how to add knowledge without creating conflicts
---

# Central context

This folder is the intelligence layer above the 11 `trader-*` skills. The
skills provide data and calculations. These documents provide the rules,
the knowledge, and the discipline that govern how the skills are used.
Nothing in `context/` changes a skill's behaviour; it governs how Claude
uses the skills' output.

## Authority hierarchy

If two documents or instructions conflict, the higher level wins.

| level | what | where |
| --- | --- | --- |
| 1 | Safety and explicit human authorization | `TRADING_RULES.md` (rules 9 to 11, hard defaults), `USER_PROFILE.md` authorization switches |
| 2 | Central trading rules | `TRADING_RULES.md`, `TRADING_IDENTITY.md`, `TRADING_PHILOSOPHY.md`, `TRADE_VALIDATION.md`, `SKILL_COORDINATION.md`, `DAILY_WORKFLOW.md` |
| 3 | Risk management | `RISK_MANAGEMENT.md`, risk values in `trader/config.json`, the `/trader-risk` verdicts |
| 4 | Validated strategy definitions and knowledge | `STRATEGIES.md` (only entries marked EVIDENCE-SUPPORTED or ESTABLISHED), `MARKET_STRUCTURE.md`, `TECHNICAL_ANALYSIS.md`, `PSYCHOLOGY.md`, `KNOWLEDGE_BASE.md` |
| 5 | Experimental research | `research/`, `memory/strategy_experiments.md`, UNVALIDATED strategies |
| 6 | Individual skill recommendations | The output of any `trader-*` skill |

Level 1 rules cannot be waived by Claude. Only the user, in their own words
or in their own config, can change a Level 1 setting.

Special cases:

- A risk BLOCK is Level 3 output that no Level 4 to 6 item can override.
- A scanner or Time Machine result is Level 6 evidence. It is never a reason
  to relax a Level 1 to 3 rule.
- The user's explicit instructions in the conversation outrank the files
  except at Level 1 and for the risk block: those two are protections that
  stay on even if asked to switch off, unless the user changes their own
  config and profile (the human owns the limits, Claude does not loosen
  them on its own).

## File map

```
CLAUDE.md                   central control file (project root)
context/                    rules and knowledge (this folder)
  TRADING_IDENTITY.md       who Claude is and must not be
  TRADING_PHILOSOPHY.md     evidence tiers and the analytic framework
  TRADING_RULES.md          the twelve rules, risk-block authority
  RISK_MANAGEMENT.md        limits, loss types, procedures, tool gaps
  TRADE_VALIDATION.md       the 14-stage pipeline
  STRATEGIES.md             strategy cards with evidence status
  MARKET_STRUCTURE.md       sessions, time zones, regimes, halts, calendar
  TECHNICAL_ANALYSIS.md     indicators and how they interact
  PSYCHOLOGY.md             failure modes, checklist, coaching
  KNOWLEDGE_BASE.md         sources, glossary, audited facts
  SKILL_COORDINATION.md     the 11 skills and their data contracts
  DAILY_WORKFLOW.md         the daily checklist
  USER_PROFILE.md           the user's own parameters and authorizations
memory/                     accumulated, evidence-based records
research/                   investigations that are not yet rules
config/                     the config template
scripts/                    scripts/preflight.py and scripts/setup.sh
trader/                     files the skills read and write (generated)
.claude/skills/             the 11 skills, linked by scripts/setup.sh
```

## Which documents are authoritative for what

- Rules: `TRADING_RULES.md`. Limits: `trader/config.json`. Procedures for
  limits the tools do not enforce: `RISK_MANAGEMENT.md`.
- Strategy status: only the label in `STRATEGIES.md`, which must agree with
  `memory/strategy_experiments.md`.
- Performance numbers: only `memory/performance.md`, computed from
  `memory/trading_journal.md`.
- Facts about the pack: `KNOWLEDGE_BASE.md` and `SKILL_COORDINATION.md`.
  If a skill's `SKILL.md` changes, re-audit those two.

## How to add new trading knowledge

1. Find or add the source in `KNOWLEDGE_BASE.md` (an S-number).
2. Put the claim in the document that owns the topic, one place only, with a
   tier label and the S-number. Other documents link to it instead of
   restating it.
3. If it affects a rule, a limit, or a strategy, follow "How to update"
   below instead of editing those files directly.

## How to update strategies

1. Register a hypothesis in `memory/strategy_experiments.md` before testing.
2. Record the results there, with costs, slippage, sample size, and out-of-
   sample results.
3. Change the label in `STRATEGIES.md` only if the evidence threshold is met.
   The change goes in `memory/decision_history.md` with the date and the
   data.

## How to record lessons

Daily, in `memory/lessons_learned.md`, as observable behaviours with the
journal entries that show them. Promote a lesson to a rule only after it
recurs and the user agrees; then edit `TRADING_RULES.md` and log it.

## How to prevent conflicting rules

- One home per fact. Numbers for limits exist only in `trader/config.json`.
- Link, do not copy.
- Before adding a rule, search all of `context/` and `CLAUDE.md` for the
  topic (`grep -ri "<topic>" context CLAUDE.md`).
- A new rule must state its level. A rule that lowers safety at Level 1 or 3
  needs the user's explicit instruction and a `decision_history.md` entry.
- `tests/test_trading_system.py` checks that required files exist, that links
  resolve, that safe defaults are stated, and that no em dashes slip in.
  Run it after editing.

## What is intentionally not here

- No personal account data, API keys, or credentials. Ever.
- No performance claims that are not from recorded trades.
- No automated order execution.
