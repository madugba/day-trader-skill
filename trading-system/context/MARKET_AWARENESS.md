---
name: MARKET_AWARENESS
description: Proposed daily market-awareness timeline and a process to keep the knowledge base current (not scheduled)
---

# Market awareness routine (PROPOSED, nothing is scheduled)

Authority level: 4 (process). This is a proposal. No scheduled task, trigger
or reminder exists for it, and none is created until the user says yes in
words. Scheduled or background runs may only research and write notes. They
never place or prepare orders (TRADING_RULES.md).

## Honest limits

Claude does not hold live market knowledge. Its training data is old and the
market changes by the minute. What it can do is look things up with tools,
cite the source and time, and say what it could not check. A routine like the
one below makes the picture current. It never makes it complete or certain.
Free data is delayed and unofficial. Everything is labelled with source and time.

## Daily timeline (ET, regular US session; convert to the user's zone once set)

The user's time zone is in `USER_PROFILE.md`. Days with a US market holiday or
early close are checked first (MARKET_STRUCTURE.md).

| when (ET) | check | tools and sources | output |
| --- | --- | --- | --- |
| Evening before (about 18:00 to 20:00) | Next day's calendar: earnings after the close, macro releases, central bank speakers, ex-dividend, halts, index changes. Overnight news. Review of the day's journal. | `/trader-news`, earnings and macro calendar source, SEC filings via `/trader-analyst` | Short "tomorrow" note in `memory/market_observations.md` |
| Pre-market (about 7:00 to 9:00) | Index futures and overseas markets, dollar, yields, oil, gold, bitcoin. Overnight movers and why. 8:30 data results. Regime call: trade, trade small, or stand aside. | `/trader-scanner` premarket, `/trader-news`, data tools from the tool shortlist | Regime call and a ranked watchlist of at most 5 with the catalyst and levels |
| Open (9:30 to 10:00) | Watch only. Opening range forms. Gap behaviour. Who is trapped. | Live data, `/trader-entry` for the range | Update the watchlist, confirm or drop the plan. No entries before the configured time. |
| Morning window (about 10:00 to 11:30) | Best structured period. Execute or refuse the plan. Check news headlines every 30 minutes. | `/trader-alerts`, `/trader-news` | Plan cards, trade management recommendations |
| Midday (about 11:30 to 14:00) | Lull. Re-check breadth and sectors. Review open trades. Prepare for the 14:00 events. | `/trader-alerts` | Reduce or stand aside by default |
| Afternoon (14:00 to 15:30) | Fed or data at 14:00. Trend continuation or reversal. Last entry cutoff at the configured time. | live data | Management only after the cutoff |
| Close (15:30 to 16:00) | Flat by the configured time. Closing imbalance and index rebalances. | broker positions via `/trader-broker` | Confirm flat or the user's explicit decision to hold |
| Post-market (16:00 to 20:00) | Earnings reactions, after-hours movers, tomorrow's catalysts. | `/trader-news`, SEC filings | Journal, lessons, performance (memory update protocol) |
| Weekly (weekend) | Week review, next week's calendar (central banks, CPI, jobs, expiry), sector rotation, performance recompute, experiments review. | memory files, calendar sources | Weekly note, any proposal to change a rule goes to `memory/strategy_experiments.md` |

Forex and crypto add their own checkpoints: the London open (about 3:00 ET),
the London to New York overlap, the Asian session, rollover (about 17:00 ET),
and the weekend for crypto. See MARKET_PLAYBOOKS.md.

## What each check must answer

1. **Trend.** Index, sector and instrument, on the daily, hourly and
   intraday timeframe: up, down or range, and the level that would change it.
2. **News.** What is new since the last check, from a source with a time. Is
   it priced in? Does it touch an open position or the watchlist?
3. **Macro calendar.** What prints today and when. Anything in the holding
   window is a stand-aside or a smaller size, by rule.
4. **Sector and breadth.** Leaders, laggards, whether the move is broad.
5. **Volatility and liquidity.** VIX, average range, spreads, the time of day.
6. **Conflicts.** Does anything contradict the plan? Write it down.

## Keeping the knowledge base current

| cadence | action |
| --- | --- |
| Every session | Read the memory files named in `CLAUDE.md`. Re-verify any "recalled" or "verify" item that the plan depends on before relying on it. |
| After each trade or day | Update journal, lessons, performance and observations per `memory/README.md`. One fact has one home. |
| Weekly | Skim for stale facts: hours, holidays, fees, rule thresholds, tool versions. Re-check the items marked verify in ORDER_FLOW_AND_ORDER_TYPES.md and MARKET_STRUCTURE.md. |
| Monthly | Recompute performance with sample sizes. Review strategies against `memory/strategy_experiments.md`. Check the tool shortlist for new or broken tools and any security notices. |
| Quarterly | Review regulatory changes (day trading rules, settlement, short sale rules), broker terms, and whether the playbooks still match the market. |
| On a surprise | A halt, a crash, a rule change or a lesson: write it to `memory/lessons_learned.md` and `memory/market_observations.md` the same day. |

Source discipline: prefer primary sources (exchange, SEC, central bank,
broker) over summaries. Add a source and date in `context/KNOWLEDGE_BASE.md`
when a new fact is added. Never write a number from recall as a fact. Never edit
the rules from one observation.

## Automation (designed, not active)

The forex briefs now have a ready-to-activate design with Berlin times in
`OPERATING_PARAMETERS.md`. The table below is the original US-equity sketch.

### Original sketch (needs the user's yes, not created)

| run | what it would do | what it must not do |
| --- | --- | --- |
| Weekday pre-market brief | Run the pre-market checks and post a short brief: regime call, watchlist, calendar | Place, prepare or queue any order |
| Weekday post-market review | Update memory notes and post the day's summary | Change any config or rule |
| Weekly review | Weekly note and stale-fact check | Same |

Cost and effort: each run uses model time and data calls, and a failed data
fetch must be reported, not guessed around. Times would be set in the user's
zone. Asking the user once: "Do you want these three runs, and at what
times?" Until a yes, none exist.
