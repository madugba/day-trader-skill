---
name: LIVE_FEEDS
description: Live and near-live market data sources for forex, stocks and crypto, compared, with a primary and a backup
---

# Live data feeds

Date: 2026-12-23. Status: open. Authority level 5 (research).
Question: which feed closes the stale-data gap for a EUR/USD demo start, and
for stocks and crypto later? Sources: vendor docs and directory pages read
this session (stored copies, some weeks old). Nothing was signed up for,
connected or run. Any plan, price or limit below can have changed: confirm
on the vendor's own page. Items marked "not stated" were not on the page read.

## The gap today

- The repo's stock skills use free Yahoo and Stooq data: unofficial and
  delayed. Fine for scanning, not for a plan that depends on the price now.
- This cloud session can only reach an allow-listed set of hosts, which does
  not include the trading data providers below. So a live feed has to run
  where the user runs Claude (the user's own computer or VPS), or be pasted in.
  Claude cannot see a live quote from here and will not pretend to.

## Comparison

| source | markets | connects by | latency and delay | free tier and cost | limits | data shape | notes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| MT5 terminal, the broker's own feed | forex, CFDs on the broker's list | MT5 built-in MCP (build 6060), a community MT5 MCP, or the MetaTrader5 Python package (Windows terminal) | Real-time ticks from the broker, as fast as the terminal's connection | Free with a demo account. Needs an MQL5.community account for the built-in AI features | Broker's own. Frozen when markets close | Tick and bars, spread, depth for some brokers | The price you actually trade at, so the best feed for execution decisions. Demo prices can differ a little from live |
| OANDA v20 API (practice account) | forex, some CFDs | REST and streaming WebSocket, personal token | Real-time streaming ticks (per vendor page) | Practice account is free per the page. Data cost not stated | Not stated on the page | Ticks, bars from 5 seconds to monthly, history from 2005 | A second broker's price: a good cross-check. Eligibility by country not stated: check for Germany |
| Twelve Data | forex, stocks, crypto, ETFs | Official MCP (hosted with OAuth or local with a key), REST, WebSocket | Not stated on the pages read: verify real-time access on the plan | Not stated | Credits-based: verify | Bars, indicators, prices | Convenient as a backup. Confirm forex real-time on the plan before relying |
| Massive (formerly Polygon.io) | stocks, options, forex, crypto, futures | MCP (hosted or local) with an API key, REST, WebSocket | Depends on plan: not stated on the page | Paid plans: check pricing | Plan based | Aggregates, trades, quotes | Strong breadth, check the forex tier |
| Alpha Vantage | stocks, forex, crypto, indicators | Official MCP, REST | Not stated | Free key: 25 requests a day, 5 a minute. Paid from about 50 USD a month with 75 a minute | The free tier is too small for live monitoring | Bars | Good for indicators and history, not a live feed on the free tier |
| Alpaca market data | US stocks, options, crypto | Official MCP, REST, WebSocket | Free plan: real-time but IEX only (one exchange, not the full market). Full all-exchange feed on a 99 USD a month plan | Free plan, paid plan as stated | Free: 30 websocket symbols, historical data limited to the latest 15 minutes | Quotes, trades, bars | The natural stock feed for the paper broker. IEX is a partial picture of volume. Forex not covered on the page |
| Binance public market data | crypto | REST and WebSocket on market-data-only hosts, no key needed | Real-time streams | Free | Rate limits exist: not on the page read | Klines, trades, depth | Best free crypto feed. Cross-check against a second exchange |
| Yahoo and Stooq (current repo skills) | stocks, some forex | Free endpoints used by the skills | Delayed, unofficial | Free | Informal | Bars | Analysis only, never the quote for a plan |
| TradingView official MCP (paid plans) | multi-asset | MCP | Delayed in the beta unless the plan and exchange data say otherwise: the answer's `notice` field says which | Paid, with a daily call limit by plan | 10 to 500 calls a day | Quotes and OHLCV | Analysis and a second look: DELAYED unless the notice says real-time. Terms limits: `research/tooling/TRADINGVIEW.md` |

Not checked this session, worth a look if the above fall short: TraderMade,
Finnhub, Tiingo, Dukascopy (free tick history), FXCM, Coinbase and Kraken
public feeds, CoinGecko (aggregated, slower).

## Recommendation

| market | primary | backup and cross-check |
| --- | --- | --- |
| Forex, EUR/USD first | The MT5 demo terminal's own broker feed, read through the MT5 MCP. It is the price the demo trades at | OANDA practice streaming if available for the user's country, else Twelve Data or Massive on a plan verified to have real-time forex |
| US stocks (later) | Alpaca free IEX stream for paper, upgrade for the full feed if live | The repo's Yahoo skills for scanning only |
| Crypto (later) | Binance public streams | A second exchange's public feed |

Cost: the primary forex feed is free with a demo. Backup feeds range from
free practice accounts to paid plans: ask before paying anything.

## What the user would need to set up (nothing done yet)

1. An MT5 demo account (broker still to be chosen) on a terminal build 6060 or
   later, an MQL5.community account, and the AI trading setting on
   "require manual confirmation".
2. Claude Code or Desktop running on the user's own machine, with the MT5 MCP
   added by the user, passwords in the user's environment, never in chat.
3. Optional backup: an OANDA practice account and a personal access token, or a
   Twelve Data or Massive account with an API key, stored in environment
   variables.
4. Windows for the MT5 terminal (or a Windows VPS). Check the terminal's
   requirements on your system.

## The rule that goes with it

`context/DATA_FRESHNESS.md` and `python3 scripts/datacheck.py`: no plan on a
stale, delayed or unverified quote.

## Limits

- Vendor pages describe features, not measured latency. Test latency on the
  real connection: compare the tick time to a trusted clock.
- Free feeds can lag, throttle or drop under load, exactly when markets move.
- No feed makes the data certain: spreads widen, quotes freeze, brokers requote.
