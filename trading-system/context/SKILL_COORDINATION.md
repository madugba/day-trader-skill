---
name: SKILL_COORDINATION
description: What each of the 11 skills reads, writes, depends on, and how failures are handled
---

# Skill coordination

Authority level: 2 (it implements the pipeline in TRADE_VALIDATION.md). Built
from reading each skill's `SKILL.md` and its Python tool. The skills are
unchanged; the `trader/` directory is the integration layer.

Working directory: the trading-system folder. All paths below are relative to
it. Each tool also accepts explicit file flags.

## Data flow

```
scanner -> news -> entry -> exit -> timemachine -> budget -> risk -> broker
                                |                                   |
                                +-> alerts (stop, target, flat-by) <-+
analyst, pelosi: context for the catalyst stage (not on the order path)
```

## Skill table

| skill | does | reads | writes | feeds | depends on |
| --- | --- | --- | --- | --- | --- |
| `/trader-scanner` | Builds the US stock universe; daily-close setup scan; opening-range breakout scan | Nasdaq Trader symbol files, Yahoo spark/chart, `trader/config.json` (`no_entries_after`) | `trader/universe.txt`, `trader/watchlist.json` | news, entry (via `hits[].symbol`) | network |
| `/trader-news` | New headlines and 8-K filings per ticker, price move vs. yesterday | `trader/watchlist.json`, `trader/plan.json`, `trader/portfolio.json`, Yahoo RSS, SEC EDGAR, `trader/config.json` (`sec_user_agent`) | `trader/state/news.json` | the human and the catalyst stage | scanner (optional); SEC user agent for filings |
| `/trader-entry` | Calls the entry: first closed bar above the opening range or a level | Yahoo bars, `trader/watchlist.json`, `trader/config.json` | `trader/entry.json` | exit | scanner or user pick |
| `/trader-exit` | Stop and target plan, long only | `trader/entry.json`, `trader/config.json`, Yahoo bars (ATR stop) | `trader/plan.json` | timemachine, budget, alerts, news | entry |
| `/trader-timemachine` | 10,000-replay Monte Carlo and, for `orb`, the history of the same rule | `trader/plan.json`, 60 days of Yahoo 5-minute bars | `trader/timemachine.json` | the human; precedes budget | exit |
| `/trader-budget` | Whole-share size from four limits; one bracket order proposal | `trader/config.json`, `trader/plan.json`, `trader/prices.json`, `trader/portfolio.json` | `trader/orders.json` | risk | exit; config; today's plan |
| `/trader-risk` | PASS or BLOCK against limits | `trader/orders.json`, config, portfolio, prices, `trader/state/broker.json` | `trader/state/risk.json` | broker | budget (or broker flatten) |
| `/trader-broker` | Tickets, records the user's yes, builds flatten tickets, logs fills | `trader/orders.json`, `trader/state/risk.json`, `trader/plan.json`, `trader/portfolio.json` | `trader/state/broker.json`, `trader/portfolio.json`, `trader/orders.json` (flatten) | risk (next day limits), alerts | risk PASS; broker connector (external) |
| `/trader-alerts` | Price, time, and opening-bell alerts; quotes | `trader/plan.json`, `trader/alerts.json`, Yahoo, `trader/portfolio.json` | `trader/state/alerts.json`, `trader/prices.json` | budget, risk (fresh prices) | exit |
| `/trader-analyst` | Quarterly numbers from SEC XBRL, earnings 8-K | SEC EDGAR | `trader/metrics.json` (with `--metrics`) | the catalyst stage | SEC user agent |
| `/trader-pelosi` | House PTR disclosures | House Clerk index and PDFs, `trader/portfolio.json` | `trader/state/pelosi.json`, `trader/state/ptr-pdfs/` | information only | network; `pdftotext` optional |

Pelosi and analyst data are context, never signals. Disclosures are weeks old.

## Failure handling

General rule: a failed tool run is reported with its plain-line reason and
the stage stops. Claude does not substitute remembered or invented data.

| skill | typical failure | response |
| --- | --- | --- |
| scanner | market closed, before 9:50, no hits, partial scan | Say what was and was not scanned. Never call a partial scan "the market". |
| news | no `sec_user_agent` (filings skipped), feed down | Say filings were skipped. Treat missing news as unknown, not as "no news". |
| entry | waiting, expired, no data | Report the status. Never call a trigger early. |
| exit | refuses (stop at or above entry, risk too tight, entry stale) | Report the reason and the fix. Never loosen. |
| timemachine | fewer than 20 sessions, entry bar missing | Report refusal. Do not proceed on remembered odds. |
| budget | no budget, zero shares, stop too far, plan from another day | Report the reason. Check preflight. |
| risk | BLOCK | Final. See TRADING_RULES.md. |
| broker | not READY, reply not recorded, order failed or denied | Do not retry without a new check and a new yes. |
| alerts | quote source down, 429 | Use the broker connector's quote if configured, or tell the user. |
| analyst / pelosi | SEC user agent missing, data lag | Say what is missing. The analyst warns when facts lag a filing. |

## How the central context governs each skill

| skill | governed by | what Claude adds |
| --- | --- | --- |
| scanner | TRADING_RULES 8, 12; STRATEGIES status labels | Names counts; a hit is "matched a rule"; never picks for the user |
| news | TRADING_RULES 4; RISK gap/earnings | Opens sources before relying; flags earnings inside the window |
| entry | STRATEGIES entry criteria | Refuses to call an unclosed bar |
| exit | TRADING_RULES 1, 2; RISK stops | Adds the thesis and the invalidation in words; the stop must fit ATR noise |
| timemachine | TRADING_RULES 5; STRATEGIES evidence | Quotes seed and verdict exactly; notes history exists only for orb |
| budget | RISK_MANAGEMENT; preflight | Refuses to size until preflight passes |
| risk | TRADING_RULES 7; risk block authority | Adds procedural checks (positions, losses, drawdown, earnings) that can only restrict |
| broker | TRADING_RULES 9, 10, 11; TRADE_VALIDATION 10, 11 | Never calls a broker tool without the three gates |
| alerts | TRADE_VALIDATION 12 | Confirms the three alerts to the user |
| analyst | TRADING_RULES 4 | Flags earnings date source |
| pelosi | KNOWLEDGE_BASE evidence hierarchy | Says "public filing, weeks old, not an edge" |

## Conflicts between the central context and skill instructions

Audited by reading all 11 `SKILL.md` files against these rules. No direct
contradiction was found in the order path: every skill that can lead toward
an order says it never places an order and defers to `/trader-risk` and the
user's yes. Differences that matter:

1. **Defaults vs. user values.** The skills fall back to author defaults and
   treat null or 0 limits as off. The central context requires explicit user
   values; `scripts/preflight.py` enforces it (see RISK_MANAGEMENT.md).
2. **Targets.** The exit skill defaults to a 2R target and the example
   walkthrough uses 1R. The central context does not pick; the strategy and
   the user do.
3. **`min_reward_risk` default is 1.0** in the pack. The central rules do not
   set a number, but they require the user to choose and acknowledge the
   value.
4. **Flat-by 15:55 and the 15:30 entry cutoff** are pack defaults. They are
   kept as defaults unless the user changes them.
5. **Skills say the Time Machine's verdict is "printed by the tool, repeat
   it".** Claude repeats it and adds context; it never rewrites it.
6. **Config key coverage.** Max simultaneous positions, consecutive losses
   and drawdown have no keys. Claude enforces them by procedure
   (RISK_MANAGEMENT.md).

When a skill's instruction and a central rule conflict in future, the
central rule wins and the discrepancy is recorded in `memory/decision_history.md`.

## Missing integrations and unsupported capabilities

- No shorting, bear flags, or breakdown planning (long only).
- No VWAP, EMA, MACD, relative strength, or volume profile computation.
- No automatic earnings-calendar check (advisory via news and analyst).
- No automatic regime classification.
- No tool for the journal, performance, or experiment bookkeeping (these are
  manual Markdown files; Claude updates them with the user).
- No backtest engine beyond the Time Machine's single-plan replay and its
  `orb` history. No portfolio-level backtesting.
- No tracking of consecutive losses, drawdown, or simultaneous positions.
- No broker connector is bundled; the user sets one up per `/trader-broker`.
- No live market-data feed. All quotes are free, unofficial, delayed.
- Calendars cover 2026 and 2027 only.

## Skill invocation names

Installed as a plugin the skills are namespaced
(`/day-trader-skill:trader-scanner`). Installed project-locally with
`scripts/setup.sh` they are plain `/trader-scanner`. This repository's docs
use the plain names.
