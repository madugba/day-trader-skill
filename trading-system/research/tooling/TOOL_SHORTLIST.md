---
name: TOOL_SHORTLIST
description: Ranked MCP servers, plugins and brokers for day trading, with setup effort, cost and risk
---

# Tool shortlist: MCP servers, plugins, brokers

Date: 2026-12-23. Status: open (research note, authority level 5).
Question: which MCP servers, plugins and platforms should Claude use to
research, analyse, and (later, with approval) open and close trades and read
profit and loss, across forex, crypto and equities?
Sources: vendor docs and directory pages listed at the end. Claims about what
a tool can do are T2 (vendor description, not tested here). Nothing in this
list has been installed, connected or run. Verify each item before use:
projects change, and several are single-maintainer.

## Ground rules for every tool below

1. Paper, demo or sandbox first. Live only after the user sets limits in
   `context/USER_PROFILE.md` and says so in words, per `context/TRADING_RULES.md`.
2. Read-only first. Turn on trading tools last, one broker at a time.
3. Every order still needs all three gates (risk PASS for that exact order,
   the user's explicit yes, the platform's own approval step). An MCP server
   that can place orders is a hazard until those gates are in place.
4. Credentials go only in the user's own MCP config or a secrets manager.
   Claude never asks for, prints or stores keys.
5. Use a dedicated sub-account or demo account with limited funds.
6. Servers that listen on a network port need a firewall or tunnel. Do not
   expose any of them publicly.

## Tier A: research and data (no order tools, lowest risk)

| rank | tool | what it does | setup | cost | risk |
| --- | --- | --- | --- | --- | --- |
| 1 | Built-in `trader-*` skills (this repo) | Scan, news, entry, exit, sizing, risk gate, alerts, simulation. Already installed. | none | free | Yahoo data is unofficial and delayed. No VWAP, EMA or MACD tools yet. |
| 2 | SEC EDGAR MCP (community, stefanoamorelli) | Filings, XBRL, Form 4 insider trades. | local install, no key | free | HTTP mode has no auth: keep it private. Equities only. |
| 3 | ForexFactory calendar MCP (community, kjpou1) | Economic calendar events by day or week, with prompts for daily prep. | local install plus a headless browser | free | Likely scrapes a website (fragile, terms unclear), small project. Cross-check with an official calendar. |
| 4 | Alpha Vantage MCP (official) | Quotes, FX, crypto, indicators, economic series. | free API key | free tier is rate limited, paid tiers exist | Key needed. Check current limits. |
| 5 | CoinGecko or CoinPaprika MCP | Crypto prices, market data, DEX pools. | remote server or local | free tier, key raises limits | No derivatives or technical analysis. |
| 6 | FRED or FXMacroData style macro MCPs | Rates, CPI, jobs, central bank series for FX context. | key for FRED | free | Community projects, verify freshness. |
| 7 | TradingView official MCP (public beta, paid plans) | Quotes, OHLCV, screener, news, calendar, alerts, Pine scripts, paper trading | paid plan, connect in the Claude connectors | paid plan | Data is delayed in the beta. Personal use only, no storing data, no alert-to-order links. Full notes in `research/tooling/TRADINGVIEW.md` |
| 8 | TradingMCP, stockscreen-mcp, AlphaSift (community screeners) | Screens and indicators over Yahoo and CoinGecko data. | local install | free | Single maintainers, unaudited, same delayed free data. Good for filling the VWAP and EMA gap, but test against known values first. |

Marketplace plugins found in the Anthropic directory (not enabled here, not
connected): ValuEdge "Trading Skills" and "Day Trading Journal and Prep"
(skills plus market data, screener, technical analysis and trading MCP
servers), Blocksize Market Data (crypto, read-only), American Fox (strategy
results, cannot trade, vendor may hold the assets it covers, treat as
marketing), Anthropic's market-researcher and Finance plugins (research and
accounting, not trading). ValuEdge overlaps this repo's skills and its trading
server needs an account: review it before connecting, do not install by default.

## Tier B: broker and platform bridges (can trade: paper or demo only at first)

| rank | tool | markets | paper mode | approval controls | setup | cost | risk |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | Alpaca official MCP (alpacahq) | US stocks, ETFs, options, crypto | yes, paper is the default (`ALPACA_PAPER_TRADE`) | toolsets can hide trading tools; no read-only flag documented | uv or Docker, paper keys | free paper account; live US only | The repo's broker skill already targets Alpaca, so this is the natural first connection. Setting paper off means real money. |
| 2 | MetaTrader 5 built-in MCP (MT5 build 6060, July 2026, per MetaQuotes release notes) | forex, CFDs, metals, indices via the user's broker | demo not stated in the notes: test it | the user can allow, block, or require manual confirmation per AI trade, per that page | MQL5.community account, enable in the terminal, demo login | free; broker dependent | Verify in the terminal's own docs. This is the preferred MT5 route: it keeps approval inside the terminal. |
| 3 | Community MT5 servers (for example ariadng metatrader-mcp-server, MIT) | same as above | demo account | none beyond what the terminal enforces | Python plus a running MT5 terminal, usually Windows or a Windows VPS | free | Has close-all tools and an SSE mode with no authentication. Password may sit in command-line arguments: use an env file. Demo only. |
| 4 | cTrader official MCP (local and remote, beta) | forex, CFDs (IC Markets, Pepperstone and others, per a comparison page) | demo account | each order confirmed by the user | cTrader ID | free in beta | Beta. Check that your broker permits it. |
| 5 | Capital.com MCP (open source, per a comparison page) | CFDs, forex | demo by default | preview and confirm each order | local install | free | CFDs lose money for most retail clients. Check your country allows them. |
| 6 | Tradier MCP | US stocks, options | paper token (`PAPER_TRADING`) | no read-only mode documented | API token | account needed for data | Fewer controls than Alpaca. |
| 7 | tastytrade MCP (open source, self-hosted) | stocks, options, futures, crypto | sandbox (no market data there) | read-only flag, dry-run plus 60-second confirmation token on orders, notional cap | Node 22, OAuth credentials | account needed | Production is the default. Always set `TASTYTRADE_ENV=sandbox` first. Seven cancel and alert tools skip the dry run. |
| 8 | Interactive Brokers: community MCP (code-rabi, alpha) and IBKR's own draft-only MCP | global stocks, futures, forex, options | paper (`IB_PAPER_TRADING`) | read-only flag on the community one; the official one only drafts orders | IB Gateway, Node 18+ | account needed | Community server is alpha and starts a background gateway. Prefer the official draft-only route when available. |

### Crypto exchanges

| tool | what it does | risk |
| --- | --- | --- |
| CCXT MCP (open source) | One interface to 100+ exchanges, data and orders | Inherits each exchange's quirks. Key theft is the main risk. Use trade-only keys with no withdrawal rights, plus an IP allowlist. |
| Bybit official MCP (very large tool set) | Market data without a key, trading with a key | Perpetual futures are leveraged. Use testnet. Expose only the tools needed. |
| Binance community MCP (testnet supported) | Spot and futures | Community code. Testnet only at first. |
| Hyperliquid, on-chain agent wallets | Perps via wallet keys | Private keys in config. Not for a first setup. |
| Hummingbot MCP | Market making, grid, arbitrage | Algorithmic strategies are out of scope for a discretionary, manually approved day trader. |

Exchange keys: enable reading and spot or futures trading only, never
withdrawals.

## Recommended setup order

1. Now: the 11 built-in skills, plus Alpha Vantage or SEC EDGAR for data (read-only).
2. Next: Alpaca MCP on a paper account, trading tools limited by toolset until the user is ready. This also exercises `/trader-broker`.
3. For forex: an MT5 demo account on the user's broker, with the terminal's own confirmation setting on "manual".
4. For crypto: CoinGecko data first, then exchange testnet via CCXT or the exchange's own server.
5. Live money: not before the profile is filled in, a paper track record exists in `memory/performance.md`, and the user says so in words.

## Offers for the user to add (needs the user's sign-in)

Nothing was connected. The only broker-type connector found in the registry
was Scalable Capital (EU investor, account and order tools). It is not needed
for the setup above. Everything else here is a local install the user runs on
their own machine with their own keys.

## Limits of this research

- Directory pages and comparison sites mix vendor claims with marketing. They
  were read, not tested. No server was run.
- Tool counts, versions and prices change quickly: re-check before relying.
- A tool existing is not evidence it is good. None of these has been backtested
  or validated as part of a strategy. Strategies stay UNVALIDATED.

## Sources

- Glama, stock market MCP servers comparison (glama.ai/mcp/best/stock-market)
- TraderSpy crypto MCP comparison (vendor blog, self-interested)
- compareforexbrokers.com MCP page (MT5, cTrader, TradingView, Capital.com, IBKR)
- GitHub: alpacahq/alpaca-mcp-server, ariadng/metatrader-mcp-server, kjpou1/forexfactory-mcp, code-rabi/interactive-brokers-mcp
- docs: developer.tastytrade.com MCP page, docs.tradier.com MCP page
- Anthropic plugin directory and connector registry searches, 2026-12-23
