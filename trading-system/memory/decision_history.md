---
name: decision_history
description: Log of changes to rules, settings, and strategy status, with the reason
---

# Decision history

Append-only. Every change to a rule, a setting, a limit, an authorization, or
a strategy status is recorded: date, what changed, who decided, why, and the
evidence. Unrecorded changes are a process failure.

## Template

```
### YYYY-MM-DD  <short title>
- Changed: <file or setting, old value -> new value>
- Decided by: <user | Claude at the user's request>
- Why:
- Evidence or source:
- Level (1 to 6) and any conflict resolved:
```

## Entries

### 2026-12-22  Central trading brain created
- Changed: added `trading-system/` (context, memory, research, config template, preflight and setup scripts, tests). No skill was modified.
- Decided by: the user asked for it; built by Claude.
- Why: a persistent intelligence and discipline layer above the 11 skills.
- Evidence or source: repository audit, see `context/KNOWLEDGE_BASE.md`.
- Level: all settings start at safe defaults: paper, no live, manual approval, no options, no margin, no shorts, no automatic execution. USER_PROFILE.md STATUS: unconfigured.

### 2026-12-23  Starter plan inputs recorded (demo only)
- Changed: `context/USER_PROFILE.md` gains a table of the user's stated values. Nothing else. STATUS stays unconfigured, all authorizations stay no, trading stays demo and manual approval.
- Decided by: the user, by voice (may be misheard: reconfirm in writing before any live step). Recorded by Claude.
- Why: the user gave capital (500 EUR demo), country Germany, time zone Europe/Berlin and agreed the proposed risk limits (0.5% per trade, 3R daily).
- Evidence or source: the thread messages of 2026-12-23. Broker still open.
- Level: 1 (authorization) not changed, 3 (risk parameters) proposed values confirmed.

### 2026-12-23  Operating parameters set by Claude under delegation
- Changed: added `context/OPERATING_PARAMETERS.md`: trading windows in Berlin time, daily profit target +3R, trade cap 2, two losses in a row ends the day, weekly loss 6R, drawdown pause 10%, review cadence, daily briefs designed but not active. `scripts/daystate.py` applies them. The loss limits (0.5% per trade, 3R daily) were already confirmed by the user.
- Decided by: Claude, under the user's spoken delegation ("take full ownership", choose hours and the daily maximum loss and profit, supply only the account). Reconfirm in writing before any live step.
- Why: the user asked for no more questions except the broker account. Defaults are conservative and tighten-only.
- Evidence or source: the thread messages of 2026-12-23. No limit was loosened. Live money remains the user's explicit switch. No scheduled task was created.
- Level: 3 (risk parameters). Level 1 authorizations unchanged.
