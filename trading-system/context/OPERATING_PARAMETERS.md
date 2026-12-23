---
name: OPERATING_PARAMETERS
description: The trading hours, daily loss and profit stops, trade cap, review cadence and briefs Claude owns, and what stays the user's
---

# Operating parameters

Authority level: 3 (risk management), set by Claude under the user's explicit
delegation of day-to-day ownership (2026-12-23, by voice, so reconfirm in
writing before any live step). The user said: take full ownership, choose the
hours and the rest, set a maximum loss and a maximum profit for the day, and
supply only the broker account. These parameters are for the EUR 500 MT5 demo
plan in FOREX_STARTER_PLAN.md.

## What stays the user's

1. Moving from demo to live money: the user's explicit switch, only after the
   scale-up gates in FOREX_STARTER_PLAN.md are met.
2. The broker account and every credential. Never in chat.
3. Loosening any limit (a bigger risk per trade, a larger daily loss, more
   trades). Claude may tighten a limit at any time and says so. Loosening needs
   the user's written yes and a `memory/decision_history.md` entry.
4. Approval of each order. Plans that are not approved before their trigger
   passes or their window ends expire: a missed trade is not chased. So the
   hours below are when Claude works. Trades happen only when the user is there
   to approve them.

## Decisions (Claude owns these)

| parameter | decision | why |
| --- | --- | --- |
| Pair | EUR/USD only until 30 counted demo trades | One clean record sooner |
| Risk per trade | 0.5% (2.50 EUR), ceiling 1% | Confirmed by the user |
| Max daily loss | 3R (7.50 EUR). Stop for the day when hit | Confirmed by the user |
| Daily profit target | +3R (7.50 EUR). Stop for the day when hit | A good day ends in profit, not in giving it back to overtrading. Symmetric with the loss limit. Reviewed at 30 trades |
| Trades per day | 2 | Fewer, better trades |
| Losses in a row | 2 ends the day | Same limit as the cap, so it stops a third look at a bad day |
| Weekly loss | 6R (15 EUR): no new trades until a written review | A bad week is a signal to learn, not to trade harder |
| Drawdown pause | 10% below peak (50 EUR): pause, review, return at half size | Protects the account |
| Open positions | 1 | Simple and clear |
| Worst-case rule | The worst case of a new trade plus open trades must fit inside the daily loss limit | Planned losses are added up, as in RISK_MANAGEMENT.md |
| Minimum reward to risk | 2.0 after spread | See CAPITAL_AND_GROWTH.md |

Run `python3 scripts/daystate.py` before every plan. It reads
`memory/fx_demo_log.csv`, counts Berlin days and ISO weeks, and returns STOP
with reasons when a limit is reached. A STOP means no new plan, only
management of an open trade.

## Trading hours (Berlin time, Monday to Friday)

| block | time | what |
| --- | --- | --- |
| Prep A | 08:30 to 09:15 | Higher timeframe read, calendar, data check, alert levels |
| Window A | 09:15 to 11:45 | London morning. Entries allowed |
| Pause | 11:45 to 14:15 | No entries. Review, journal, rest. Lull and low liquidity |
| Prep B | 14:15 to 15:00 | Re-read after the 14:30 data, fresh quote, updated plan |
| Window B | 15:00 to 17:30 | London and New York overlap, after the 14:30 release has settled. Entries allowed |
| Flat | by 18:00 | Close or have a stop in place that fits the plan. Never over the 23:00 rollover |
| Friday | Window A as usual. Window B entries until 16:00. Flat by 17:00 | Weekend gap risk and thin liquidity |

Stand aside 30 minutes either side of Tier 1 events (jobs, CPI, central bank
decisions). If an event falls inside a window, the window shortens around it.
The window clock follows Berlin time through daylight saving changes. For a few
weeks in March and around late October the US and EU clock changes differ by one
week and the New York timing shifts an hour: use the equivalent ET times
(MARKET_STRUCTURE.md) and re-check each time.

Start date: the counted demo record starts on the first full normal-liquidity
week once the account is ready, no earlier than Monday 2027-01-04. Trades
taken before that (the holiday weeks) are marked `warmup` in the log notes and
do not count toward the 30 and 50 trade gates, although they do count for the
daily and weekly limits.

## Review cadence

| when | what |
| --- | --- |
| After each window | Journal and `memory/fx_demo_log.csv` from the MT5 history (real fills only), scorecard rows, lessons |
| Daily, after Window B | Day summary: limits used, plan versus result, what to do tomorrow |
| Weekly, Sunday 18:00 Berlin | Week review, next week's calendar, stale-fact check, performance recompute with sample size |
| Monthly, first Sunday | Scorecard review by method and alignment, parameter review (tighten only by default) |
| At 30 counted trades | Review the second pair, the profit target and the window times |
| At 50 counted trades | Scale-up gate review for the user: demo versus live |

## Daily briefs (designed, ready to activate, NOT active)

No scheduled task exists. They are switched on only when the user supplies the
account and says so. Each run only researches and writes notes. None may
place, prepare, queue or modify an order, change a setting, or touch a
credential, and each states the data source and time of every number.

| run | Berlin time | does | writes |
| --- | --- | --- | --- |
| Pre-London brief | 08:15 Mon to Fri | Regime call and bias per MULTI_TIMEFRAME.md, calendar for the day, news since yesterday, key levels, alert levels to set, daystate and data check | `memory/market_observations.md` and the thread |
| Pre-overlap brief | 14:00 Mon to Fri | The 14:30 release plan, refreshed bias and levels | same |
| Close review | 18:15 Mon to Fri | Journal check against MT5 history, limits used, lessons | journal and lessons, as a draft for the user to see |
| Weekly review | Sunday 18:00 | Week review, calendar, stale facts, performance | `memory/performance.md` and notes |

Rules for activation: schedule in Europe/Berlin time so DST is handled; skip
weekends and days the forex market is closed; if a data fetch fails, report it
and stop that run rather than guess; the user can switch them off at any time.
Activating needs a scheduled task for each run and the user's yes.

## Changing these parameters

Write the change, the reason and the evidence in `memory/decision_history.md`.
Tighten freely. Loosen only with the user's written yes. Update
`context/USER_PROFILE.md` to match.
