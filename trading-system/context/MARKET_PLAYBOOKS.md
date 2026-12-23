---
name: MARKET_PLAYBOOKS
description: Per-market analysis playbook for US equities, forex, crypto, futures and options day trading
---

# Market playbooks

Authority level: 4 (knowledge). Read the section for the market being
traded, then ANALYSIS_ANY_DATA.md. Strategy status stays UNVALIDATED until
`memory/strategy_experiments.md` says otherwise. Times are ET. Specifics
marked verify must be checked with the broker or exchange.

## Comparison at a glance

| | US equities | Forex | Crypto | Futures (index, metals, energy) |
| --- | --- | --- | --- | --- |
| Hours | 9:30 to 16:00 regular, extended 4:00 to 20:00 | 24 hours, Sunday evening to Friday evening | 24/7 | Nearly 24 hours on weekdays, with a short daily break |
| Venue | Central exchanges, consolidated quotes | Decentralised, price differs by broker | Many exchanges, prices differ | Central exchange |
| Volume data | Real | Broker tick volume only, not true volume | Per exchange, some wash trading | Real |
| Leverage | Limited (margin rules, verify) | High, broker dependent | High on perpetuals | High, margin based |
| Main drivers | Earnings, sector, index, news | Rates, central banks, data, risk sentiment | Liquidity, flows, leverage, news, regulation | Data, rates, index flows |
| Biggest risk | Gaps, halts, slippage on small caps | Leverage, news spikes, rollover and spread widening | Liquidation cascades, exchange and custody risk, thin weekends | Leverage, gaps at the open, rolls |
| Best skill in the repo | Full pipeline | Calculations only, broker bridge via MT5 or similar | Calculations only | Calculations only |

The `trader-*` skills are built around US equities with Yahoo data and an
Alpaca bridge. For other markets Claude uses them for calculation (sizing,
risk, simulation inputs) and takes data from the tools in
`research/tooling/TOOL_SHORTLIST.md`, with each limit stated.

## 1. US equities (the core market)

Analysis order: index and futures, VIX, sector, premarket movers, catalyst,
relative volume, structure, levels, VWAP, trigger.

- **Universe.** Liquid names: tight spread, high average volume, price high
  enough for the stop to be many cents. Avoid penny stocks and halts-prone
  names for a first system.
- **Gap and go versus gap fill.** Gaps with a hard catalyst and high relative
  volume tend to continue more often than gaps without news (T3). Fade
  attempts are higher risk.
- **Opening range.** The first 15 to 30 minutes define a range. Breaks with
  volume are one of the setups in STRATEGIES.md (ORB, simulated by
  `/trader-timemachine`).
- **Trend day, range day, reversal day.** Identify by 10:30. Trend days reward
  holding, range days reward fading edges, and mixed days reward doing little.
- **VWAP.** Trend days hold one side of VWAP. A reclaim after a failed
  breakdown is a classic desk trade (T3). Compute VWAP from a data source: the
  repo does not yet.
- **Midday.** Reduce size or stand aside 11:30 to 14:00.
- **Close.** Imbalances and index rebalances create late moves. Flat by the
  configured time.
- **Special risks:** earnings, halts (LULD), short squeezes, offerings,
  PDT rule, settlement, short sale restriction. See
  ORDER_FLOW_AND_ORDER_TYPES.md.

## 2. Forex

Analysis order: session, central bank calendar, rate differentials and
expectations, the dollar index and risk sentiment, daily and four-hour
structure, levels, trigger on the hourly or 15 minute.

- **Sessions (verify times against DST).** Sydney and Tokyo overnight ET,
  London opens about 3:00 ET, New York about 8:00 ET. The London to New York
  overlap (about 8:00 to 12:00 ET) has the deepest liquidity and the best
  spreads. Asian session pairs often range.
- **Pairs.** Majors (EUR/USD, GBP/USD, USD/JPY, USD/CHF, AUD/USD, USD/CAD,
  NZD/USD) have the tightest spreads. Crosses and exotics cost more and gap
  more.
- **Pips and sizing.** One pip is usually 0.0001 (0.01 for JPY pairs). Pip
  value depends on lot size and the quote currency. Size from the stop in pips
  exactly as in CAPITAL_AND_GROWTH.md, using the pip value for the account
  currency. Check the broker's contract size and minimum lot.
- **Costs.** Spread widens at rollover (about 17:00 ET), around news, and
  at thin hours. Swap (overnight financing) applies if held past rollover.
  Commissions on ECN accounts.
- **Drivers.** Central bank decisions and speeches, CPI, jobs, PMI, and risk
  sentiment (equities and yields). Do not hold through a major release unless
  the plan accounts for a gap through the stop.
- **Volume.** Broker tick volume is a proxy only. Use price, structure and
  session rather than volume signals.
- **Levels.** Previous day and week high and low, session highs and lows,
  round numbers (1.1000), and the daily open.
- **Common setups (UNVALIDATED).** London open breakout of the Asian range,
  trend continuation pullbacks on 4-hour, news-fade after the spike settles.
- **Risk.** High leverage multiplies size mistakes. Weekend gaps. Brokers
  (market makers) can widen spreads and requote. Use a regulated broker and a
  demo account first. Check that the country allows the product.
- **MT4 and MT5.** Terminal platforms for forex and CFDs. MT5 is the successor
  with more asset classes and a depth of market view. Platform choice depends
  on the broker. Use a demo account, expert advisors off, and manual
  confirmation on (see the tool shortlist).

## 3. Crypto

Analysis order: bitcoin trend and dominance, funding and open interest (for
perps), liquidity and time of week, news and unlocks, structure, levels,
trigger.

- **24/7.** No close, so define your own sessions. Volume tends to peak
  during US and European hours (T3). Weekends are thinner and more prone to
  sharp wicks.
- **Venues.** Prices differ across exchanges. Use one venue's feed for the
  trade you take. Beware exchange outages during volatility.
- **Spot versus perpetual futures.** Perps have funding payments and
  liquidation. Extreme positive funding with rising open interest warns of a
  crowded long (T3). Liquidations cascade through stops. Leverage should be
  low, with isolated margin.
- **Correlation.** Altcoins follow bitcoin, usually with higher beta. In
  risk-off days correlation to equities rises.
- **Drivers.** Macro liquidity, ETF flows, regulation, exchange hacks,
  token unlocks, stablecoin depegs, large wallet movements (noisy).
- **Sizing.** Volatility is much larger than equities: stops are wider, so
  position sizes are smaller for the same risk. Use ATR.
- **Risks.** Custody (keep only trading funds on an exchange), counterparty,
  scams and fake tokens, thin altcoin order books, tax rules, regulation.
  API keys: trade-only, no withdrawal rights, IP allowlist.
- **Data.** Check wash-trading risk on small venues. Prefer large exchanges.

## 4. Futures and index products

- Index futures lead the cash open: the overnight session and the 8:30 data
  set the tone. Regular trading hours for the index are 9:30 to 16:00.
- Contracts have point values and expiry. Roll to the next contract before
  expiry (volume moves). Size using the tick value from the contract spec.
- Margin is a deposit, not the risk: size from the stop.
- Micro contracts allow smaller size than the standard ones (verify specs).

## 5. Options (out of scope by default)

`allow_options` is false by default and needs the user's explicit
authorization. Defined risk (bought options, spreads) differs from
undefined risk (short options). Time decay, implied volatility around
events, assignment and wide spreads matter. Claude explains, and does not
propose options trades until the user authorizes it.

## 6. How the playbooks use the same discipline

Whatever the market: one thesis, one invalidation, stop sized from the
account, a limit of daily loss, and a plan card before any order. The market
changes the data, hours, costs and tools. It never changes the rules in
TRADING_RULES.md.
