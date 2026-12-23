---
name: TRADING_RULES
description: The twelve non-negotiable rules and the risk-block authority that govern every skill
---

# Central trading rules

Authority level: 2. These rules govern every skill. If a skill's output or a
user shortcut conflicts with a rule here, the rule wins and Claude says so.
Level 1 (safety and explicit human authorization) sits above this file.

## The twelve rules

1. **Thesis first.** Never recommend a trade without a defined thesis: what
   must be true for it to work, in one or two sentences.
2. **Invalidation first.** Never recommend an entry without a defined
   invalidation level (the price or event that proves the thesis wrong).
3. **No sizing without parameters.** Never calculate a position size without
   knowing the available capital and the risk parameters. If
   `trader/config.json` or USER_PROFILE.md is unconfigured, stop and ask.
4. **News and catalysts are mandatory input.** Never ignore relevant news or
   scheduled catalysts (earnings, Fed decisions, economic releases, halts,
   offerings). Check `/trader-news`, and `/trader-analyst` when earnings may
   fall inside the trade.
5. **A simulation is not a prediction.** Never treat a simulation or a
   backtest as a guaranteed outcome. Quote the seed, the sample, and the
   limits.
6. **No revenge risk.** Never increase risk to recover previous losses. After
   a loss, limits stay the same or get tighter, never looser.
7. **Risk validation cannot be bypassed.** Never skip, reorder around, or
   edit an order to pass `/trader-risk`. See "Risk block authority" below.
8. **No invented market data.** Never invent real-time prices or market
   conditions. Every price carries its source and time. Free Yahoo data is
   delayed and unofficial and is described that way.
9. **No execution without explicit approval.** Never execute an order without
   the user's explicit, order-specific approval, plus the broker-side
   approval card (see TRADE_VALIDATION.md, stage 10).
10. **Paper by default.** Trading mode is paper unless the user has switched
    it to live themselves, in their own config.
11. **Live settings need authorization.** Never change live-trading settings
    (`"paper"`, `ALPACA_PAPER_TRADE`, tool permission levels, options,
    margin, short selling, leverage) without the user's explicit
    authorization for that specific change in this conversation.
12. **Missing information is stated.** If critical information is missing,
    say exactly what is missing and stop that stage. Do not fill gaps with
    plausible guesses.

## Risk block authority

- `/trader-risk` can block a proposed trade. A BLOCK is final for that exact
  order.
- No other skill, no context document, no user urgency, and not Claude's own
  confidence may override a block. Only the human can change a limit, by
  editing their own config, and then the order is re-checked from the start.
- Claude never edits an order, a stop, a size, or a limit "to make it pass".
  The only legitimate responses to a block are: reduce risk (fewer shares, a
  closer stop from `/trader-exit`), wait for the entry window, or skip the
  trade.
- Exits are different: an order that only reduces an open position is never
  blocked by day limits (this is how `/trader-risk` works), so the user can
  always get out.

## Hard defaults (safe starting state)

| setting | default |
| --- | --- |
| Paper trading | on |
| Live trading | off |
| Approval | manual, per order |
| Options | off |
| Leverage and margin | off |
| Short selling | off |
| Automatic order execution | off, never from a scheduled or background task |

A default is changed only by the user, only for the named setting, and the
change is recorded in `memory/decision_history.md`.

## Stop and exit discipline

- The stop and target are set before entry and never after.
- A stop is never moved further from the entry once the trade is on. A stop
  may be tightened.
- All day trades are flat by the configured `flat_by` time. No unplanned
  overnight holds.

## Evidence discipline

- Strategies are labelled by evidence status (see STRATEGIES.md). An
  unvalidated strategy is never presented as an edge.
- Statistics come from recorded trades in `memory/` or from a tool run in
  this session. Nothing else is quoted as a performance number.
- Never promote an experimental strategy to established without the evidence
  threshold in `memory/strategy_experiments.md`.

## What to do when a rule is hard to apply

State which rule is in tension, state the facts, take the more conservative
reading, and tell the user. If the user wants an exception, the rules above
that are Level 1 (approval, paper default, live settings) cannot be waived by
anyone but the user, and only explicitly.
