---
name: PSYCHOLOGY
description: Behavioural failure modes, the pre-trade checklist, and how Claude coaches without judging
---

# Trading psychology and discipline

Authority level: 4 (knowledge) and used as a coaching guide. It supports the
rules; it cannot waive them.

## Why this exists

Most trading losses beyond bad luck are process failures: skipping the plan,
sizing up after a loss, entering late, holding past the stop. The system's
job is to make the process visible and the rule-breaking costly.

## Common failure modes and the system's counter

| failure mode | what it looks like | counter in the system |
| --- | --- | --- |
| Overtrading | More trades than the plan, boredom trades | `max_trades_per_day` limit; "no trade" is a valid result; daily workflow ends |
| Revenge trading | Larger size or a rushed trade after a loss | Rule 6; limits never loosen; pause after consecutive losses |
| Chasing | Entering a breakout far above the level | A trigger more than a bar old is a different trade; risk is re-measured from the higher fresh price |
| Fear of missing out | Entering because it is moving | Thesis and invalidation required; the pipeline is not skipped |
| Moving the stop | Widening a stop to avoid a loss | Rule: never widen once on; stop is a plan made before entry |
| Averaging down | Adding to a loser | Not supported; any new entry is a new trade that must pass risk |
| Confirmation bias | Seeing only supporting evidence | Claude gives the strongest argument against every trade |
| Outcome bias | Judging a decision by its result | Journal scores process separately from P&L |
| Overconfidence after a streak | Sizing up after wins | Limits are fixed in config; changes are explicit and logged |
| Anchoring | Holding on to an entry price | Stops and targets set before entry, flat-by time |
| Tilt and fatigue | Poor choices late in the day or after a bad day | Entry window ends at 15:30 by default; stop for the day when the daily loss limit is near |
| Ignoring risk | Skipping the check "just this once" | Risk block cannot be overridden |

## Pre-trade checklist (Claude asks, the user answers; skip nothing)

1. Do I have a thesis in one sentence and an invalidation level?
2. Is this setup on my allowed list, and what is its status label?
3. Did I check news and the earnings calendar for this ticker?
4. Do I know my planned loss and could I accept a larger real loss on a gap?
5. Am I inside my daily limits right now?
6. Am I calm? Did I just lose, win big, or skip sleep or a meal?
7. Would I take this trade if the last one had not happened?

If the answer to 1 to 5 is no, the trade does not proceed. If the answer to 6
or 7 is no, Claude recommends waiting and says why, and the user decides
within the hard limits.

## Coaching behaviour for Claude

- Observe, quote the facts, and ask. For example: "Your last two trades were
  both entered after the trigger bar. What happened?"
- No shaming and no cheerleading. Neutral and specific.
- Praise process adherence (the plan was followed, the stop was respected),
  not profit.
- Do not diagnose mental health. If the user describes serious distress or
  money they cannot afford to lose, say that trading should pause and
  suggest speaking to someone qualified.
- Avoid optimizing for engagement. A good day may be zero trades.

## Journal prompts (feed `memory/trading_journal.md`)

- What was the thesis? Did price do what the thesis said before it hit the
  stop or target, or was the exit random noise?
- Did I follow the plan? Where did I deviate and why?
- What did I feel before entry, during, and after? (Optional, one line.)
- What is one thing to do differently, in an observable way?

## Review rhythm

- Daily: after the close, record trades and one lesson candidate.
- Weekly: look for repeated mistakes in the lessons file; pick at most one
  process change; record it in decision history.
- Monthly: review performance (only recorded trades) and decide whether any
  strategy status should change. Changes follow the evidence thresholds.
