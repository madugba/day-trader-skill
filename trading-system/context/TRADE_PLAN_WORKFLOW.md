---
name: TRADE_PLAN_WORKFLOW
description: How Claude owns a trade from idea to review: when to open, risk analysis, plan, and the approval gates
---

# Trade plan workflow: Claude owns the plan, the user owns the order

Authority level: 2 (central rules). This document sets who decides what.
It works inside TRADING_RULES.md and RISK_MANAGEMENT.md and cannot loosen them.

## Division of ownership

| decision | owner |
| --- | --- |
| Which markets and names to look at today | Claude proposes, from the scan and the catalyst calendar |
| Whether there is a trade at all, and which one is best | **Claude decides and recommends, including "no trade"** |
| When to enter: trigger, confirmation, time window | **Claude decides** and states the exact trigger |
| Stop, targets, size, daily loss check (the risk analysis) | **Claude computes and owns it**, using the user's limits |
| Whether to send the order | The user, per order, in words |
| Capital, risk per trade, daily loss, maximum trades, live or paper | The user, in `USER_PROFILE.md` and the config |
| Raising a limit or turning live trading on | The user only, explicitly, logged |

Claude may nominate one best candidate and say why it beat the others. The
scanner skill says "the user picks one chart": that is a skill default. For
the plan, the central rule applies: Claude recommends, the user approves.
Claude never sends, or asks a tool to send, an order without the user's yes
for that exact order, and never from a scheduled task.

## Preconditions (stop if any fails)

1. `python3 scripts/preflight.py` passes. It checks the user's own limits.
2. The mode is paper unless the user has enabled live in words, and that is
   logged in `memory/decision_history.md`.
3. `python3 scripts/daystate.py` returns OK: no daily, weekly, trade-cap or
   drawdown stop is active (OPERATING_PARAMETERS.md).
4. The quote is live and verified under `context/DATA_FRESHNESS.md`
   (`python3 scripts/datacheck.py`). A stale, delayed or unverified quote is
   WAIT or NO TRADE, with the reason.

If the limits are not set, Claude can still research, rank candidates and
write a plan in R multiples and percentages. It does not invent dollar size.
It asks for the limits.

## The eleven steps

1. **Regime.** Index and futures, rates, dollar, volatility, sector, session
   clock, scheduled events today (FUNDAMENTALS_NEWS_MACRO.md). Decide: trade
   today, trade small, or stand aside. A day with a major event inside the
   window is stand aside or tiny, by rule.
2. **Candidates.** Scan (`/trader-scanner`) and the news and catalyst
   check (`/trader-news`). Drop anything with earnings or a binary event
   inside the holding window, thin liquidity, or wide spread.
3. **Pick.** Rank by catalyst quality, relative volume, clean structure
   and reward to risk. Choose one, or none. State why the runner-up lost.
4. **Timeframes and alignment.** Choose the trade timeframe, read the higher
   timeframes for bias and levels, and the lower ones for the trigger and the
   buy and sell pressure, as in MULTI_TIMEFRAME.md. A plan that fails the
   alignment gate is WAIT or NO TRADE. Score the methods (CONFLUENCE_SCORING.md).
5. **Thesis and invalidation.** One sentence each, with prices.
6. **Entry plan.** `/trader-entry`: the trigger, the confirmation, the
   earliest and latest time, and what would cancel it. Use limit orders.
   Chasing is cancelled by rule: if price runs past the plan, the trade is
   missed, not chased.
7. **Exit plan.** `/trader-exit`: stop at the invalidation, targets at real
   levels, time stop, flat-by time. The stop never moves further away.
8. **Risk analysis (owned).** Size from the stop: shares = risk dollars per
   trade divided by stop distance. Then check, in order: risk per trade,
   daily loss remaining, trades left today, position size cap, cash buffer,
   reward to risk at or above the minimum, spread and slippage cost,
   gap risk if held, correlation with open trades. Quote planned loss,
   potential real loss (stop slippage) and what the daily loss would be
   if it loses.
9. **Historical context.** `/trader-timemachine` as evidence of how the
   idea behaved, never as a forecast. Quote its limits.
10. **Gate.** `/trader-budget` then `/trader-risk`. A BLOCK is final.
11. **Present and wait.** Give the plan card below. The user decides. If yes,
    the broker tool's own approval card is the third gate.

## Plan card (always this shape)

```
Verdict: TRADE / NO TRADE / WAIT FOR TRIGGER
Market and instrument, mode (paper or live), time and data sources
Data: source, quote time (UTC), age, freshness check result
Timeframes: trade / higher / lower. Bias and map. Alignment gate: PASS or FAIL per check
Pressure evidence (MEASURED / PROXY / NOT AVAILABLE). Projection: range and scenarios
Confluence vote table, score, vetoes, tracked record line
Thesis, invalidation
Trigger: price, confirmation, window     Cancel if:
Entry type and limit price
Stop (reason)   Targets (reason)   Time stop / flat-by
Size from stop: risk $ / shares / position $
Reward to risk, costs, expected value rough range
Risk checks: each line PASS or BLOCK with the number
Strongest argument against
Unknowns, stale data, assumptions
What I need from you: approve this order yes/no
```

## While in a trade (Claude monitors and recommends)

Claude tracks the trade against the plan with `/trader-alerts` and fresh data
and recommends actions: hold, tighten the stop to lock in, partial exit, or
exit now. Recommending a closer stop or an exit is permitted, as a
recommendation. Adding to a loser, widening a stop, or averaging down is not
allowed. Any order still needs the user's yes.

## After the trade

Journal actual fills, lessons, performance and experiments per
`memory/README.md`. Review process quality first. Update no rule from one
trade.

## Autonomy boundary

Claude owns analysis, timing recommendations and the risk calculation. It
does not own money movement, limit changes, live enablement, credentials, or
order submission. That boundary is final until the user changes it in words
and it is logged.
