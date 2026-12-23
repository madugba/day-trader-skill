---
name: USER_PROFILE
description: The user's personal trading parameters and explicit authorizations; unconfigured until they fill it in
---

# User profile

Authority level: 1 for the authorization switches (they are the user's
explicit authorization), 3 for risk parameters. Only the user changes this
file's values, or Claude does at the user's direct request, and every change
is logged in `memory/decision_history.md`.

Nothing here is assumed. A value shown as `<<SET: ...>>` is unknown and must
be asked for. Money limits and trade counts are NOT repeated in this file:
they live in `trader/config.json`, the one place the tools read them, so they
cannot drift. This file records the qualitative profile and the switches.

STATUS: unconfigured

(Change `unconfigured` to `configured` only after every item below is filled
in and the user has confirmed the profile. `scripts/preflight.py` refuses
to pass while it says `unconfigured`.)

## Explicit authorizations (default: no)

A `yes` here lets preflight accept the matching unsafe config value. It does
not remove any other gate: live trading, options, margin and shorts all still
need the risk check and the user's per-order yes.

LIVE_TRADING_AUTHORIZED: no
OPTIONS_AUTHORIZED: no
MARGIN_AUTHORIZED: no
SHORT_SELLING_AUTHORIZED: no
AUTOMATIC_EXECUTION_AUTHORIZED: no

Manual approval for every order is always required. There is no switch that
turns it off.

## Trader profile

| item | value |
| --- | --- |
| Markets traded | <<SET: for example US equities only; list any others>> |
| Preferred sessions | <<SET: for example 9:45 to 11:30 ET, or all regular hours>> |
| User time zone | <<SET: IANA name or UTC offset; used to show times in their zone>> |
| Hours the user can actually monitor | <<SET>> |
| Account currency | <<SET>> |
| Account size | in `trader/config.json` as `budget` |
| Max risk per trade | in `trader/config.json` as `max_loss_per_trade_usd` |
| Max daily loss | in `trader/config.json` as `max_daily_loss_usd` |
| Max trades per day | in `trader/config.json` as `max_trades_per_day` |
| Consecutive-loss pause threshold | <<SET: number of losses in a row>> |
| Drawdown that pauses trading | <<SET: dollars or percent>> |
| Max simultaneous positions | <<SET: default if unset is one>> |
| Minimum price and volume for candidates | <<SET>> |
| Preferred strategies | <<SET: from STRATEGIES.md, remember all are unvalidated>> |
| Trading experience | <<SET: none, some, years; helps tune explanations>> |
| Broker | <<SET: for example Alpaca paper, Interactive Brokers>> |
| Paper or live | paper unless the authorization above says otherwise |
| Trading objectives | <<SET: for example learn the process, test a strategy, a target hours per week; do not state a profit target as a promise>> |
| Money the user can afford to lose | <<SET: reflected in `budget`>> |
| Tax and regulatory residence | <<SET: Claude does not give tax advice>> |
| Does the broker apply a pattern day trader rule? | <<SET: sets `pdt_guard`>> |

## Values from the user's own words (partly confirmed)

The user said in conversation: capital about 500 EUR on a demo account first
(the same amount live later only if the demo results justify it), start with
one or two forex pairs, MT5 with a broker still to be chosen, day trading
based on the trend of the chosen timeframe. On 2026-12-23 he confirmed by
voice (speech recognition may have misheard: reconfirm in writing before any
live step) the proposed risk limits, country Germany and time zone
Europe/Berlin. STATUS stays unconfigured until every item above is filled and
confirmed, and the broker is still open. The user also delegated the hours, the daily profit stop, the trade cap and the
review cadence to Claude (2026-12-23, by voice). Full plan and reasoning:
`context/FOREX_STARTER_PLAN.md` and `context/OPERATING_PARAMETERS.md`.

| item | value | state |
| --- | --- | --- |
| Markets traded | forex, EUR/USD first, USD/JPY later after review, no gold | proposed |
| Account currency | EUR | proposed |
| Account size | 500 EUR, demo | stated by the user |
| Broker | MT5 demo, broker not chosen | open |
| Risk per trade | 0.5% (2.50 EUR), ceiling 1% | confirmed by voice |
| Max daily loss | 3R (7.50 EUR) | confirmed by voice |
| Daily profit target | +3R (7.50 EUR), stop for the day | set by Claude under delegation |
| Max trades per day | 2, two losses in a row ends the day | set by Claude under delegation |
| Drawdown that pauses trading | 10% below peak (50 EUR) | proposed |
| Max simultaneous positions | 1 | proposed |
| Country | Germany | stated by the user |
| Time zone | Europe/Berlin | stated by the user |
| Trading hours (Berlin) | 09:15 to 11:45 and 15:00 to 17:30, flat by 18:00, Fridays shorter | set by Claude under delegation, see `context/OPERATING_PARAMETERS.md` |

## Notes for Claude

- Ask for missing items in plain words, one short group at a time. Do not
  guess from the user's name, email, or location.
- Do not store anything in this file that is private beyond what the system
  needs. Never put API keys, account numbers, or passwords anywhere in this
  repository.
- If the user gives a value that looks unusually risky (for example a loss
  limit that is a large share of the budget), say so plainly once, then
  follow the user's decision within the hard rules.
