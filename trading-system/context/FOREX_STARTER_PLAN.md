---
name: FOREX_STARTER_PLAN
description: The starter plan: 500 EUR MT5 demo, one or two forex pairs, trend-based analysis, broker criteria, scale-up gates
---

# Forex starter plan (PROPOSAL for the user to confirm)

Authority level: 3. Everything here is a proposal until the user confirms it
in words. Demo account only. Manual approval of every order stays. The user's
own words set this scope: trade a few currency pairs, start with a demo
account of about 500 EUR, go live with the same amount only if the demo
results justify it, and scale up later. Not financial advice: most retail
forex traders lose money, and leveraged products can lose more than the
deposit in some jurisdictions.

## 1. Scope

| item | proposal |
| --- | --- |
| Account | MT5 demo, account currency EUR, balance 500 EUR |
| Pairs, first block | EUR/USD only, until at least 30 demo trades are logged |
| Second pair, later | USD/JPY after the first block is reviewed (GBP/USD is the alternative). Not both at once |
| Not now | Gold (XAU/USD) and other volatile products |
| Style | Intraday to short swing, 15 minute trade timeframe |
| Direction | Both long and short, trend-aligned only |
| Positions | One at a time |
| Orders | Manual approval of each order. MT5's AI trading setting on "require manual confirmation" |

Why EUR/USD first: the deepest and most liquid pair, usually the tightest
spreads, plenty of news and data coverage, and the EUR leg needs no
conversion in a EUR account. Why not several: each pair needs its own study of
spread, session behaviour and news sensitivity. One pair gives a clean track
record in `memory/method_scorecard.csv` sooner.

Second pair: a separate pair-research pass (from stored pages dated 22 to 23 December, not a live feed, so unverified) also picked EUR/USD first and USD/JPY second. Treat any price level or range quoted from it as unchecked until read from the platform. USD/JPY needs smaller size and care: Japanese authorities have intervened in the past when the yen weakens fast. Gold was left out because its daily range is large compared with a 500 EUR account (that pass quoted about 2.6%, unverified), so even the minimum size risks too much per pip. Christmas week and the New Year have thin liquidity: waiting for normal volume in early January is sensible. GBP/USD moves more and has wider spreads, so at 500 EUR the
minimum lot risks more per pip (section 4). It is also strongly correlated
with EUR/USD, so two same-direction trades are one risk, not two. USD/JPY is
less correlated with EUR/USD and driven by yields and risk sentiment. Choose
after reviewing the first block.

## 2. Timeframes and the trend (not a one-day view)

Use MULTI_TIMEFRAME.md with these settings:

| role | timeframe | question |
| --- | --- | --- |
| Context | weekly and daily | Trend direction (structure, 50 and 200 averages), major levels, where rates and central banks are heading |
| Bias | 4 hour and 1 hour | Is the swing trend up, down or range? Where are the zones? |
| Trade | 15 minute | Entry trigger at a mapped level, stop, target |
| Trigger and pressure | 5 minute | Confirmation, VWAP side, pressure proxies |

Trades must align with the daily and 4 hour trend (the alignment gate).
Range markets: trade only the edges, with a reason. The weekly and daily read
is refreshed each evening and when a high-impact event changes the picture,
and it is recorded in `memory/market_observations.md`. A trend is not assumed
to continue because it did today: it is re-tested at each plan.

## 3. Sessions and news in Berlin time (verify DST)

The user is in Germany (time zone Europe/Berlin, CET in winter and CEST in
summer). Berlin is normally 6 hours ahead of New York. For about three weeks
in March and one week around late October and early November, the US and EU
change clocks on different dates and the gap is 5 hours: check the offset
on those weeks (MARKET_STRUCTURE.md).

| session | New York (ET) | Berlin | use |
| --- | --- | --- | --- |
| London open to midday | 03:00 to 07:00 | 09:00 to 13:00 | Main window for EUR/USD trends and range breaks |
| Lull between sessions | 07:00 to 08:00 | 13:00 to 14:00 | Often quiet: default no new entries |
| London and New York overlap | 08:00 to 12:00 | 14:00 to 18:00 | Deepest liquidity, best spreads, biggest moves |
| Late New York, Asia | 12:00 onwards | 18:00 onwards | Thin for EUR/USD: default no trading |

Decided trade windows (Berlin time): 09:15 to 11:45 and 15:00 to 17:30, flat by
18:00, Fridays shorter, never across the daily rollover (around 23:00 Berlin,
17:00 ET) or the weekend. The full schedule, the prep blocks and the reasons are
in OPERATING_PARAMETERS.md. The forex week opens Sunday about 23:00 Berlin and
closes Friday about 23:00 Berlin (verify with the broker).

Stand aside 30 minutes before and after Tier 1 events. In Berlin time, typical
ones: US jobs, CPI and retail data at 14:30; ISM and consumer data at 16:00;
the Fed decision at 20:00 and its press conference at 20:30 (outside the
windows); ECB decisions are announced in the early afternoon Berlin time
(verify the calendar each week). Germany and eurozone data (Ifo, ZEW, PMIs,
eurozone inflation) move EUR/USD in the morning window.

## 4. What 500 EUR can do (computed, not guessed)

Run `python3 scripts/fxsize.py` with a live quote for the conversion rates.
Example with an illustrative rate of 1.10 for EUR/USD (not a current price),
a 0.01 lot (micro lot, 1,000 units), 30:1 leverage:

| quantity | value |
| --- | --- |
| Pip value for 0.01 lot | about 0.09 EUR per pip |
| Risk per trade at 0.5% | 2.50 EUR |
| Widest stop that fits the minimum lot at 0.5% | about 27 pips |
| Typical 15 minute stop from structure plus ATR | often 12 to 25 pips: usually fits |
| Risk per trade at 1% | 5.00 EUR, widest stop about 55 pips |
| Margin for 0.01 lot at 30:1 | about 33 EUR (6.7% of the balance) |
| Spread cost at 0.8 pip | about 0.07 EUR |

Practical limits to say out loud:

1. **Minimum lot.** Most brokers allow 0.01 lots. Below that is impossible.
   A 0.5% risk therefore works only with stops under about 27 pips. A wider
   stop is a REFUSE: skip the trade or find a tighter structural stop. Never
   raise the risk to fit.
2. **Position size is fixed at one or two steps.** At 500 EUR the lot is 0.01
   for nearly every trade, so risk is controlled by the stop distance and the
   choice of trade, not by sizing.
3. **Costs matter.** A spread of 1 pip is about 4% of a 2.50 EUR risk. Check
   the broker's spread and commission on EUR/USD during your hours. Also
   swap if a trade crosses rollover. Day trade flat by the end of the window.
4. **Profits are small in euros.** A 2R winner at 0.5% is about 5 EUR. This is
   a learning account. The aim of the demo is a trustworthy record, not income.
5. **Leverage rules (Germany and the EU, per ESMA measures applied to retail
   clients, verify with the broker and BaFin).** Leverage is capped at 30:1 on major currency
   pairs, 20:1 on non-major pairs, gold and major indices, down to 2:1 on
   crypto. Brokers must close positions when margin falls to 50% of the
   required margin, and retail accounts have negative balance protection per
   account. These caps do not make a trade safe: the daily loss limit does.
   A broker licensed outside the EU may offer far higher leverage and weaker
   protection: do not use one. Keep to 30:1 or less in the plan.
6. **Germany: tax.** Gains and losses from CFDs and forex are taxed under
   specific German rules, including limits on offsetting losses that have changed
   in recent years. Ask a German tax adviser (Steuerberater). Claude gives no tax
   advice.

## 5. Risk numbers (confirmed or set under delegation: see OPERATING_PARAMETERS.md)

| parameter | proposal for 500 EUR | in euros |
| --- | --- | --- |
| Risk per trade | 0.5% | 2.50 |
| Hard ceiling per trade | 1% | 5.00 |
| Max daily loss | 3R (1.5%), stop for the day | 7.50 |
| Daily profit target | +3R (1.5%), stop for the day | 7.50 |
| Max weekly loss | 6R (3%) | 15.00 |
| Drawdown pause | 10% below peak | 50.00 |
| Max trades per day | 2, and 2 losses in a row ends the day | |
| Max open positions | 1 | |
| Minimum reward to risk | 2.0, after spread | |
| Max margin used | 20% of balance | 100 |
| Lot | 0.01, increase only by plan after review | |
| Flat by | end of the chosen window, no trade held over rollover or weekend | |

The 0.5% and 3R loss limits were confirmed by the user. The other values were
set by Claude under the user's delegation (OPERATING_PARAMETERS.md), and can be
tightened freely and loosened only with his written yes. The stock tools'
`trader/config.json` is USD and share based: for forex the size and the risk
gate come from `scripts/fxsize.py` and the procedure in
TRADE_PLAN_WORKFLOW.md and RISK_MANAGEMENT.md (the stock skills do not size
lots).

## 6. Choosing the broker and the MT5 bridge

Criteria, in order:

1. Regulated for a German retail client: a BaFin-licensed entity, or an EU
   or EEA firm passported into Germany (for example under CySEC or another EU
   regulator), that takes German residents. It must give negative balance
   protection and keep client funds segregated. Check the firm in BaFin's
   company database and the ESMA register, and BaFin's warning list for
   unauthorised providers. Avoid unregulated offshore brokers and any bonus or
   "credit" promotions (restricted for EU retail clients).
2. MT5 available with a demo account, EUR account currency, and a
   terminal build that supports the AI and MCP features (see below).
3. The demo is opened with the same legal entity and server that would hold the
   live account, because conditions differ between entities.
4. Low EUR/USD spread and clear commission, 0.01 minimum lot, and a lot step
   of 0.01 or smaller.
5. Reliable execution, plain withdrawal terms, and demo conditions that
   match live (same spreads and execution model).

The full comparison for a Germany resident and a Nigeria resident, with the
rules, funding routes and checks, is in `research/brokers/BROKER_SELECTION.md`.
Accounts are always opened under the holder's real country of residence, and
the plan's risk limits do not depend on the leverage a broker offers.

Candidates to compare (all listed by a broker comparison page as offering
MT5; none has been checked here for BaFin or EU authorisation, whether it
accepts German clients, demo, or MCP use):
Pepperstone, IC Markets, FP Markets, Tickmill, OANDA, Admiral Markets. The
same page lists Pepperstone, IC Markets, FP Markets and others as also
offering cTrader, which has its own official MCP server: a useful fallback.
The user picks the broker and opens the account. Claude does not sign up,
fund or log in for the user.

**MT5 and the AI bridge.** MetaQuotes' release notes for MetaTrader 5 build 6060
describe built-in AI integration: MT5 can act as a source of market data and
trading functions for AI agents through MCP, external MCP clients such as
Claude Code can connect, and settings let the user allow, prohibit or require
manual confirmation for AI-initiated trading. An MQL5.community account is
required. The notes do not say whether it works with demo accounts or with
every broker's terminal, so this is the first thing to test. Fallback: a
community MT5 MCP server (Windows terminal or Windows VPS needed, no
authentication on its network mode, demo only), or manual execution by the
user from Claude's plan cards.

**Where Claude runs.** The MT5 terminal runs on the user's own computer or VPS.
This cloud session cannot reach it. Connecting Claude to MT5 means running
Claude Code or Desktop on the user's machine with the MCP configured by the
user, with passwords in the user's environment, never in chat. That step is
the user's, and Claude will walk through it when asked.

## 7. Bring-up order

1. The user opens an MT5 demo (EUR, 500) and sends the broker name and
   country (no passwords, no account numbers).
2. Confirm the risk numbers in section 5 and the user's time zone and hours.
3. Start with analysis only: plan cards for EUR/USD with no connection, the
   user placing the demo orders by hand.
4. Connect the MCP bridge read-only, then enable trading with manual
   confirmation, on demo only.
5. Log every plan and result. Track the methods in the scorecard.

## 8. Scale-up gates

| gate | requirement |
| --- | --- |
| Demo to live (same 500 EUR) | At least 50 demo trades over several weeks, positive expectancy after spread and swap, max drawdown inside 10%, rules followed on almost every trade, and the user understands and accepts the loss. The scorecard shows the record. Not before |
| First live weeks | Same pair, same 0.5% limit, same daily cap, reviewed weekly. The minimum lot means risk cannot be cut below about 0.45% per trade at a 25 pip stop |
| Second pair | After the first block of demo trades is reviewed |
| More capital or risk | Only after a positive live record, stepped up slowly, confirmed by the user in words, logged in `memory/decision_history.md` |

Demo fills are kinder than live ones (no slippage or requotes, sometimes
better spreads). Expect live results to be worse. If demo is not clearly
profitable, live will not be.

## 9. Confirmed and open

Confirmed by the user on 2026-12-23 (spoken, so reconfirm in writing before
any live step): risk limits of 0.5% per trade and a 3R daily limit, country
Germany, time zone Europe/Berlin. Open: broker choice (the user will come back
to it), the hours he can watch, and the trade windows in section 3.
