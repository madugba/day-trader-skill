---
name: BROKER_CONNECTABILITY
description: Which Germany-resident broker shortlist entries Claude can connect to, and what it could do
---

# Broker connectability for a Germany resident

Date: 2026-12-23. Status: open. Authority level 5 (research).
Builds on `BROKER_SELECTION.md` (rules, entities, checks). Sources: MetaTrader 5
build 6060 release notes, cTrader's AI agent connect help pages, and a
comparison page listing MCP support per broker, all read as stored copies on
2026-12-23. Nothing was installed, signed up for or connected. A platform
having an MCP server does not prove that a given broker allows it: the broker
has final say on its servers. Every UNVERIFIED item needs a check on the
broker's own pages or a demo test.

## The two bridges

| bridge | what it is | what Claude could do | what stays manual |
| --- | --- | --- | --- |
| MT5 built-in MCP (build 6060 and later) | The terminal itself exposes MCP; external MCP clients such as Claude Code are named. Needs a free MQL5.community sign-in. AI trading can be allowed, prohibited or set to require manual confirmation | Read quotes and account, analyze charts, and (if allowed) place and close orders. With "prohibit" it is read-only | The user installs the terminal, signs in to MQL5.community, logs into the broker account and sets the AI trading permission to manual confirmation. Demo support is not stated on the release notes page: UNVERIFIED |
| cTrader official MCP (local or remote) | Spotware's server for cTrader desktop or web. Claude.ai and Claude Code are listed as supported. Free during beta. Demo and live accounts, per a comparison page | Read account and market data, indicators and alerts, place, amend and close orders. Local setting "Require confirmation for trading operations" exists. One take-profit per position. Reading P&L is not stated explicitly beyond "account data": UNVERIFIED | The user enables the MCP server in cTrader, pastes the setup snippet, and confirms each order. Remote mode needs a token that expires |
| Community MT5 MCP servers (Python, Windows terminal) | Third-party code using the MetaTrader5 Python package | Same as above if it runs | Third-party code that would hold the broker login: higher risk. Not recommended while the built-in bridge exists |

Both bridges run on the user's own computer. This cloud session cannot reach
them, so the work happens in a local Claude session on his machine.

## Ranking for connectability (Germany resident)

Entries are from the shortlist; MT5 and cTrader columns come from one
comparison page (not tested). "German entity" is UNVERIFIED for all of them
until the broker's own country page and the BaFin or ESMA register are read.

| rank | broker | MT5 bridge | cTrader MCP | demo | why this rank |
| --- | --- | --- | --- | --- | --- |
| 1 | Pepperstone | yes | yes | UNVERIFIED for MCP use | Two bridges, so a fallback if one fails. Confirm the entity serving Germany offers both |
| 2 | IC Markets | yes | yes | UNVERIFIED | Two bridges. Confirm EU entity and MT5 and cTrader on it |
| 3 | FP Markets | yes | yes | UNVERIFIED | Two bridges. Confirm the entity serving Germany |
| 4 | Tickmill | yes | no | free MT5 demo (review page) | One bridge only. A review says it has no BaFin licence and does not name which entity serves Germany: confirm before registering |
| 5 | Admiral Markets | yes | no | UNVERIFIED | One bridge only. Check the German-language entity |
| 6 | OANDA | listed for MT5 | no | practice account | Only if its eligibility page accepts Germany residents. Its practice API is still useful as a price cross-check and for the freshness rule |

Rank 1 to 3 stay a tie in practice: the user's deciding facts are cost on
EUR/USD in his hours and whether the entity serving Germany offers a demo on
the same server as live.

## What the plan needs from the bridge

1. Read quotes with a timestamp (feeds `scripts/datacheck.py`; a stale or
   unverified quote means no plan).
2. Read account balance, equity, open positions and P&L (feeds
   `scripts/daystate.py` and the demo log).
3. Place and close orders, only after the order gates in
   `context/TRADE_PLAN_WORKFLOW.md` (risk PASS, user yes, platform
   confirmation). Manual confirmation stays on.
   Trading tools are never set to always allow.
4. Modify a stop only toward less risk (recommendation first).

Anything the chosen bridge cannot do (for example reading P&L) is done by the
user pasting the account history, and the plan stays valid.

## Test to run on the demo before choosing (user's machine)

1. Install the platform, log into the demo, connect Claude.
2. Ask Claude to read EUR/USD bid, ask and time. Compare with the terminal.
3. Place one 0.01 lot demo order through the bridge with confirmation on; check
   the confirmation prompt appears and the stop and target are attached.
4. Close it, read the P&L, and compare with the terminal history.
5. Record the result and the entity in `memory/decision_history.md`. If any
   step fails or skips the confirmation, that broker or bridge does not go
   live.
