---
name: DAILY_WORKFLOW
description: Standard daily routine and checklist before, during, and after the US session
---

# Daily trading workflow

Authority level: 2. This is the standard routine. Times are ET with the
user's local time added once USER_PROFILE.md has a time zone. If today is a
weekend or an NYSE holiday, the workflow is a review day only (run
`python3 .claude/skills/trader-alerts/alerts.py clock` to check).

Working directory: the trading-system folder.

## 0. Session start (every day, before anything else)

- [ ] `python3 scripts/preflight.py` passes. If it fails, fix the config
      with the user first.
- [ ] Context loaded per the protocol in `CLAUDE.md`.
- [ ] Today's date, the market clock, and early-close status confirmed.
- [ ] Read `memory/lessons_learned.md` and the last five journal entries.
- [ ] Today's limits restated to the user in plain words (from config).
- [ ] Confirm trading mode is paper unless the user has set live.

## 1. Before market open

Target: finished by 9:15 ET so nothing is rushed at the open.

- [ ] **Market conditions:** index and futures direction; VIX level; breadth
      if available. Cite source and time. Write a one-paragraph regime note
      (see MARKET_STRUCTURE.md). If no live data tool exists, ask the user
      for index levels and label the note "user-supplied".
- [ ] **Economic events:** list today's scheduled releases and Fed events
      with ET times; mark no-new-entry windows.
- [ ] **Overnight moves:** Asia and Europe closes or current state; futures
      change; major overnight headlines.
- [ ] **Important news:** `/trader-news` on the watchlist and on any
      holdings; read every `!` filing and every MOVING ticker.
- [ ] **Earnings check** for every candidate: `/trader-analyst` if needed;
      cite the date source.
- [ ] **Scan:** `/trader-scanner daily`; report counts and the top few by
      setup, as "matched a rule".
- [ ] **Watchlist:** the user picks 3 to 5 names at most (a user-chosen
      limit in USER_PROFILE.md if they set one). For each: setup type,
      trigger level, planned invalidation, catalyst note.
- [ ] **Plan for the day:** the maximum number of trades, the daily loss
      limit, the one setup type to focus on, and the "I will not trade if"
      conditions. Save a short plan note to the journal (date entry).

## 2. During market hours

- [ ] **Do not enter before 9:45 or after the cutoff** (config; the tools
      enforce the window for entries).
- [ ] **After 9:50:** `/trader-scanner orb` with the user's chosen `--min-volume` (its default is no minimum) (the classic read is at 10:15).
- [ ] **Monitor the watchlist:** `/trader-entry watchlist` or `check` per
      ticker; on a `/loop` only for checking, never for placing orders.
- [ ] **Evaluate setups** against STRATEGIES.md. Write the thesis and
      invalidation for each candidate.
- [ ] **Validate entries:** closed bar only; trigger not stale.
- [ ] **Calculate stops and targets:** `/trader-exit plan --write`.
- [ ] **Simulate:** `/trader-timemachine run --write --until <flat_by>`;
      report the seed, the odds, and the verdict exactly.
- [ ] **Re-read the news** for the ticker (`/trader-news`) right before
      sizing.
- [ ] **Refresh price** (`/trader-alerts quote SYMBOL --write`) so risk is
      measured from a fresh price.
- [ ] **Size:** `/trader-budget --write`.
- [ ] **Enforce risk limits:** `/trader-risk`; a BLOCK ends it.
- [ ] **Require human approval:** `/trader-broker ticket.py show`, ONE order
      at a time, the user's own explicit yes, the broker card.
- [ ] **Monitor the position:** `/trader-alerts add --from-plan`, `check`,
      record fills with `/trader-broker`.
- [ ] **Flat by the flat-by time** (default 15:55): `flatten`, `/trader-risk`,
      the user's yes, cancel bracket legs if needed.
- [ ] **Stop for the day** at the daily limit, at the max number of trades,
      or at the user's call. No exceptions to loosen.

## 3. After market close

- [ ] **Review all trades** against the broker's records (ask the user for
      fills if Claude cannot read them). Do not estimate.
- [ ] **Execution quality:** planned entry vs. fill, planned stop vs. exit,
      slippage, time from trigger to order.
- [ ] **Mistakes:** compare each trade to the pre-trade checklist
      (PSYCHOLOGY.md).
- [ ] **Record lessons:** at most three, observable, in
      `memory/lessons_learned.md`.
- [ ] **Update the journal** (`memory/trading_journal.md`) per trade.
- [ ] **Update performance** (`memory/performance.md`) from recorded trades
      only.
- [ ] **Experiments:** note any observation that suggests a hypothesis;
      register it in `memory/strategy_experiments.md`. Do not edit
      STRATEGIES.md from a single day.
- [ ] **Market observations:** one entry in `memory/market_observations.md`.
- [ ] **Tomorrow's prep:** calendar items, names to watch, any open
      positions (should be none).
- [ ] **Decision history:** record any changed setting or rule.

## Minimal version (when time is short)

Preflight, regime note, news on one ticker, one setup, full pipeline or no
trade, journal entry. Never skip risk or approval to save time.

## Weekly and monthly additions

- Weekly: review lessons for repeated mistakes; pick at most one process
  change; refresh the universe (`/trader-scanner universe`).
- Monthly: recompute performance from the journal; check any strategy for a
  status change per the evidence threshold; prune stale research notes.
- Yearly: update calendars (the pack's holiday lists cover 2026 and 2027
  only) and re-check regulatory facts in KNOWLEDGE_BASE.md.
