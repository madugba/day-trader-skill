---
name: DATA_FRESHNESS
description: The rule that refuses a trade plan on a stale, delayed or unverified quote, and how to check it
---

# Data freshness

Authority level: 2 (central rule, adds to TRADING_RULES.md rule 7). Claude
refuses to plan a trade, and refuses to call a setup valid, when the quote it
depends on is stale or unverified.

## The rule

A trade plan needs a **live, verified quote**. All must hold:

1. **Named source and timestamp.** Every price carries its source and the
   time it was struck, in UTC, from a tool or a pasted platform value.
2. **Fresh.** The age (now minus quote time) is at most 10 seconds for an
   entry decision, with the market open. For analysis of completed bars: the
   latest bar must be complete, and its close no older than one bar interval
   plus 10 seconds. "Now" is read from a trusted clock at planning time
   (a tool call), never assumed.
3. **Not delayed.** A delayed or unofficial feed (such as the free Yahoo data
   the stock skills use) is analysis only. It can inform a watchlist, never a
   plan, never an entry price.
4. **Market open.** Forex is normally closed from Friday 17:00 to Sunday 17:00
   New York time (verify the broker). Stocks: regular hours per
   MARKET_STRUCTURE.md. Frozen weekend ticks are not live.
5. **Sane spread.** Spread no more than 3 times its typical value for that
   pair and hour. A wide spread means news, rollover or a bad feed: wait.
6. **Verified.** The quote comes from the broker feed of the account that
   would trade it (the demo or live terminal), or from a second independent
   source that agrees within tolerance (1.5 pips for forex majors, 0.3% for
   crypto and stocks as a default). If two sources disagree, refuse and say
   which is which.
7. **No quote, no plan.** If any check fails or cannot be run, the verdict is
   WAIT or NO TRADE with the reason: "stale", "delayed", "unverified",
   "market closed", "spread abnormal". Claude does not fill the gap with a
   remembered price or an estimate.

TradingView data (official MCP or the charts) counts as delayed unless the
response states real-time access for that symbol. Delayed TradingView data
is analysis only, and is never the quote for a plan or the second source in
the check. Its terms also forbid storing it: do not write it to files or
memory (`research/tooling/TRADINGVIEW.md`).

## How to check

```
python3 scripts/datacheck.py --market forex --pair EURUSD --source mt5-demo \
    --quote-time <ISO UTC> --bid <bid> --ask <ask> --typical-spread-pips <n> \
    [--other-source <name> --other-mid <price> --tolerance-pips 1.5]
```

It prints PASS or REFUSE with the reasons and exits 1 on REFUSE. It checks
numbers you give it and never fetches or trades. Typical spreads come from the
broker's recent history during that hour, not from memory: if unknown, say so.

## Where it sits in the workflow

TRADE_PLAN_WORKFLOW.md precondition 3 and the plan card line "Data: source,
timestamp, age, check result". A plan older than its horizon is stale too: when
a plan waits for a trigger, the quote is re-checked at the trigger. The data
check is also re-run before the user is asked for approval.

## Stored data and memory

Prices written to `memory/` carry their source and time. A recalled number is
not a quote.
