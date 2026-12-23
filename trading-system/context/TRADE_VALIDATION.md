---
name: TRADE_VALIDATION
description: The 14-stage pipeline every proposed trade must pass, with owners and failure handling
---

# Trade validation pipeline

Authority level: 2. Every proposed trade passes all stages in order. A stage
that fails stops the pipeline. The pipeline never proceeds silently past a
failure: Claude names the stage, the reason, and what would be needed.

```
 1 MARKET ENVIRONMENT
 2 MARKET SCANNING
 3 NEWS AND CATALYST ANALYSIS
 4 SETUP IDENTIFICATION
 5 ENTRY VALIDATION
 6 EXIT AND STOP PLANNING
 7 HISTORICAL SIMULATION
 8 POSITION SIZING
 9 RISK VALIDATION
10 HUMAN APPROVAL
11 ORDER EXECUTION
12 TRADE MONITORING
13 POST-TRADE ANALYSIS
14 KNOWLEDGE UPDATE
```

Stage 0 (precondition, every session): `python3 scripts/preflight.py` passes,
and the context-loading protocol in `CLAUDE.md` has been followed.

Skill commands below assume the working directory is the trading-system
folder, so the skills read and write `trader/` here.

## Stage table

| # | stage | input | responsible | expected output | next |
| --- | --- | --- | --- | --- | --- |
| 1 | Market environment | index and futures levels, time, economic calendar, regime notes | Claude, from sourced data; `/trader-alerts clock` for the NYSE clock | A one-paragraph regime note with sources and times | 2 |
| 2 | Market scanning | universe and rules | `/trader-scanner` | `trader/watchlist.json` | 3 |
| 3 | News and catalyst | watchlist tickers | `/trader-news`, `/trader-analyst` | Per-ticker brief with sources; earnings date status | 4 |
| 4 | Setup identification | user's pick, chart data | Claude with STRATEGIES.md | A named setup, with status label and thesis | 5 |
| 5 | Entry validation | symbol, setup, level | `/trader-entry` | `trader/entry.json` (status, time, price) | 6 |
| 6 | Exit and stop planning | `trader/entry.json` | `/trader-exit` | `trader/plan.json` (entry, stop, target, flat-by) | 7 |
| 7 | Historical simulation | `trader/plan.json` | `/trader-timemachine` | `trader/timemachine.json`, odds, verdict | 8 |
| 8 | Position sizing | plan, config, prices | `/trader-budget` | `trader/orders.json` (one proposed bracket order) | 9 |
| 9 | Risk validation | orders, config, portfolio, prices, broker log | `/trader-risk` | PASS or BLOCK per order, `trader/state/risk.json` | 10 |
| 10 | Human approval | the ticket | `/trader-broker` (`ticket.py show`, `approve`), the human | A recorded explicit "yes" for that one order | 11 |
| 11 | Order execution | approved ticket | `/trader-broker` and the broker tool; the human's approval card | A placed order; `result` recorded | 12 |
| 12 | Trade monitoring | open position, plan | `/trader-alerts`, `/trader-broker fill`, `flatten` | Alerts, fills, a flat position by `flat_by` | 13 |
| 13 | Post-trade analysis | broker fills, plan, journal | Claude with the human | Journal entry: planned vs. actual, mistakes, lessons | 14 |
| 14 | Knowledge update | journal, outcomes | Claude with the human | Updates to `memory/` per the update protocol | End |

## Stage details

### 1. Market environment

- **Input:** timestamped index and futures data and the day's scheduled
  events, from a source Claude cites. If Claude has no live data tool, it
  asks the user to supply index levels or says the environment is unverified.
- **Validation:** the regime note states what is verified and what is
  assumed. Scheduled events (see MARKET_STRUCTURE.md) are listed with times
  in New York time and the user's time zone.
- **Failure:** the market is closed (weekend, holiday), data is missing or
  stale, or a high-impact event window overlaps the intended entry. The
  default response is "wait" or "paper only", not "proceed".

### 2. Market scanning

- **Skill:** `/trader-scanner daily` before the open; `/trader-scanner orb`
  after 9:50 AM ET.
- **Validation:** counts reported (fetched, usable, hits). A partial scan is
  called partial. A hit is "matched a rule".
- **Failure:** no hits, scan could not run, data failed. Stop, or scan a
  smaller named list.

### 3. News and catalyst analysis

- **Skills:** `/trader-news` (always), `/trader-analyst` (when earnings are
  near or the user asks).
- **Validation:** every filing marked `!` read; every MOVING ticker
  explained or flagged "move without a headline"; earnings date for the
  ticker checked and its source cited; headlines opened and read before
  being relied on.
- **Failure:** an earnings report, halt, offering, legal or regulatory event
  inside the trade window; paywalled or unreadable source for something that
  matters; an unexplained large move. Do not proceed to entry until the user
  has been told and has chosen to continue or skip.

### 4. Setup identification

- **Input:** the user's pick from the scan (never Claude's pick for them).
- **Output:** the strategy card, its status label (all UNVALIDATED today), a
  one-line thesis, and the invalidation level in words.
- **Failure:** no thesis, no invalidation, or a strategy marked NOT SUPPORTED
  (shorts). Stop.

### 5. Entry validation

- **Skill:** `/trader-entry check SYMBOL --setup orb|level`.
- **Validation:** only a closed bar counts; time is inside the entry window;
  a trigger more than a bar old is flagged as a different, later trade.
- **Failure:** waiting, expired, not open yet, no data. Do not "call it
  early". Wait, or end the analysis.

### 6. Exit and stop planning

- **Skill:** `/trader-exit plan --write`.
- **Validation:** stop and target exist before entry; reward:risk meets
  config; the stop fits inside normal noise (compare with ATR); stop rule
  stated; flat-by time set.
- **Failure:** refusal by the tool (stop at or above entry, target at or below
  entry, risk too tight). Report the reason and the fix. Never loosen.

### 7. Historical simulation

- **Skill:** `/trader-timemachine run --write --until <flat_by>`.
- **Validation:** the seed, the odds, the verdict line exactly as printed,
  the history line (orb only), the caveat that this is built from the
  stock's own last 60 days and is not a prediction.
- **Failure:** the tool refuses (fewer than 20 sessions, entry bar missing).
  A coin-flip or close-to-break-even verdict is reported plainly and is a
  reason to reconsider, though not an automatic stop. History and
  simulation that disagree are reported. For level setups there is no
  history line: say the evidence is thinner.
- **Note:** a clean simulation is never an approval. It cannot see events
  outside the last 60 days.

### 8. Position sizing

- **Skill:** `/trader-budget --write`.
- **Precondition:** preflight passes (budget and loss limits are set by the
  user, not defaults).
- **Validation:** which limit decided the size; planned loss at the stop; a
  note that the stop is not a guarantee.
- **Failure:** zero shares, refusal (plan for another day, stop too far for
  the max loss, reward:risk under minimum). Report the reason.

### 9. Risk validation

- **Skill:** `/trader-risk`.
- **Validation:** PASS for this exact order (fingerprint) today. Any change
  to the order means re-run.
- **Failure:** BLOCK is final. Stop the pipeline for that order. See the
  Risk block authority in TRADING_RULES.md. Claude's own extra checks (see
  RISK_MANAGEMENT.md gaps: simultaneous positions, consecutive losses,
  drawdown, earnings) are applied here as well and can also stop the
  pipeline, but Claude's checks can only add restrictions, never remove
  one.

### 10. Human approval

- **Skill:** `/trader-broker`: `ticket.py show`, then ask for a yes for ONE
  order, then `ticket.py approve --index N --reply "<their exact words>"`.
- **Validation:** compare the reply with the displayed order yourself (the
  parser checks other symbols only against the current batch, so "yes AAPL"
  on a lone TSLA order can still print "Recorded your yes"; do not treat it
  as approval). Then the tool prints "Recorded your yes". A reply such as
  "sure", "yes to all", or a yes naming another symbol is not recorded.
- **Failure:** no yes, an ambiguous yes, a different order. No execution.
- A background, scheduled, or looped task can never reach this stage's
  approval: nobody is there to say yes.

### 11. Order execution

- **Gates (all three, every time):** `/trader-risk` PASS for the exact order;
  the user's recorded yes; the user's click on the broker tool's own approval
  card ("Needs approval", never "Always allow").
- **Mode:** paper unless the user has set live themselves.
- **Failure:** denied, failed, or partially filled orders are recorded with
  `ticket.py result`. A failed order is not retried without a new check and
  a new yes.
- **This repository's setup (not a safety claim):** Claude does not call a
  broker tool unless the three gates hold. Nothing in `trading-system/`
  places an order.

### 12. Trade monitoring

- **Skills:** `/trader-alerts add --from-plan` then `check`;
  `/trader-broker fill` for the bracket's fills; `flatten` for the close by
  `flat_by`.
- **Validation:** the stop, target, and flat-by alerts are confirmed to the
  user. Alerts are information; free quotes are delayed.
- **Failure:** missed flat-by, price data unavailable. Tell the user, and
  prefer the broker's own data.

### 13. Post-trade analysis

- **Input:** actual fills from the broker, the plan, the journal template.
- **Output:** a journal entry in `memory/trading_journal.md` with planned
  risk vs. actual P&L, execution quality (slippage vs. plan), mistakes, and
  lessons. Do not fill fields Claude does not know; leave them `n/a`.
- **Failure:** missing fill data. Ask the user for it. Do not estimate.

### 14. Knowledge update

- **Output:** apply the update protocol in `memory/README.md`: journal first,
  then lessons, then performance (recomputed from recorded trades), then
  strategy experiments, then decision history. Never edit a context
  document based on one trade.
- **Failure:** conflicting rules. Resolve by authority level, record the
  decision.

## Short-circuit rules

- A stage 9 BLOCK or a stage 10 "no" ends the trade for that order.
- A failure at stages 1 to 3 usually means no trade today for that ticker.
- Re-entry after a stop-out is a new trade and starts at stage 4. It does
  not inherit approval, and it counts against daily limits.
- Stages may be run in a different order only for planning ahead (for
  example `/trader-exit --entry PRICE` before a trigger). The order that
  matters is: nothing reaches stage 8 until stages 5 to 7 are done.
