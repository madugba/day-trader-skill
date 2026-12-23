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
