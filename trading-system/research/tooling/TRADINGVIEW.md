---
name: TRADINGVIEW
description: What TradingView can and cannot do for this system, official versus unofficial, terms limits, integration design
---

# TradingView as an analysis tool

Date: 2026-12-23. Status: open. Authority level 5 (research).
Question: can TradingView be integrated as an analysis tool, and as a second
source for multi-timeframe analysis and the data-freshness check?
Sources: TradingView's own pages (MCP server docs and announcement, webhook
help page, Terms of Use at tradingview.com/policies), read as stored copies
from 22 to 23 December 2026. Nothing was signed up for or connected. This is
a reading of the terms, not legal advice: read the current terms yourself
before relying on any point, because TradingView can change them.

## 1. Official options

| option | what it gives | plan and cost | limits and risks |
| --- | --- | --- | --- |
| TradingView charts and tools, used by the human | Drawing tools (Fibonacci, trend lines, channels), many indicators, multi-timeframe layouts, volume profile on supported plans, replay, screeners, alerts | Free tier exists. Paid plans unlock more. Plan details (alert counts, indicators per chart, volume tools) were not read this session: check the pricing page | Claude cannot see a chart unless the user shares a screenshot or values. Data is delayed unless the user has the right exchange entitlement |
| Official TradingView MCP server (public beta, paid plans) | 50 tools in 10 groups: quotes and OHLCV history, screener, news, filings, economic calendar, watchlists, alerts, Pine scripts, and paper trading (12 tools). Read tools and write tools | Paid plans only. Calls a day: Essential 10, Plus 20, Premium 50, Ultimate 500. An AI subscription raises any paid plan to 500 a day and 50 a minute | Beta. Market data is delayed (per the announcement), and delay depends on plan and exchange subscriptions: each OHLCV answer has a `notice` field saying which mode applied. Personal use only. Webhook alerts cannot be created through it |
| Webhook alerts | An alert posts an HTTP request with its message to a URL | Requires two-factor authentication on the account. The help page read does not name the plan tier: check | Ports 80 and 443 only, 3 second timeout, no IPv6, can fail. Needs a public receiver the user runs. Do not put credentials in the message |
| Pine Script indicators and strategies | Custom indicators, Pine alerts, a strategy tester | Included with accounts | Strategy tester results are hypotheses: apply `research/README.md` backtest hygiene. Past results are not forecasts |
| Lightweight Charts, widgets, Charting Library | Libraries and embeds for drawing charts in your own site or app | Lightweight Charts is open source (check the licence). The full Charting Library needs an application | They draw charts. They do not hand Claude TradingView's market data. Not needed here |

Brokers: TradingView connects to selected brokers for trading from its charts
(a broker comparison page lists 16, including Pepperstone, IC Markets, FP Markets,
OANDA, Tickmill, Capital.com). TradingView's own MCP docs say AI clients should
not place or cancel broker orders. We follow that: orders go through the broker
platform with manual approval.

## 2. Unofficial options (not recommended)

| option | what it is | why not |
| --- | --- | --- |
| Community MCP servers (for example atilaahmettaner/tradingview-mcp, MIT) | 39 tools: technical analysis, screeners, backtests, using Yahoo and other public endpoints, plus the `tradingview_ta` and `tradingview-screener` libraries | Independent, not endorsed by TradingView. Those libraries reach TradingView through endpoints it has not documented. Many copies exist under other accounts and the project warns of malware in some npm copies. If used, install only from the original repository and read its code first |
| Scraping, browser automation, undocumented websockets | Pulling charts or quotes by script | The Terms of Use forbid scrapers, data-mining tools and querying undocumented endpoints or real-time feeds. Accounts can be banned for suspicious activity. Data licences are display-only |
| Selling or sharing TradingView-derived data | Datasets, signals, redistribution | Forbidden |

## 3. What the terms say, in short (check the current text)

- Market data and charts are licensed for human-readable display for personal
  or internal use. Automated trading, algorithmic decision-making and other
  machine-driven processing are prohibited. No redistribution.
- Robots, scrapers and data-mining tools are prohibited, with an exception for
  access through TradingView's official APIs.
- Content and data may not be used to train, fine-tune or test AI models.
- MCP server: for individual, personal, non-commercial use through AI clients
  you operate yourself. Do not fetch more than a request needs, do not cache or
  store data to build datasets, and do not connect alerts to order-generating
  systems. A personal AI client may process results to answer your own
  requests and show them in readable form.
- Market data subscriptions are for non-professional personal use: misstating
  status is prohibited.

## 4. What fits this project

| use | verdict |
| --- | --- |
| The user charts on TradingView and reads levels, Fibonacci zones, volume profile, multi-timeframe views, then tells Claude or pastes values | Fits. Human in the loop. Level values from a screenshot are T4: confirm against the feed |
| Alerts at planned trigger prices or indicator events, delivered to the user's phone, email or app | Fits. A human reads them, then asks Claude to re-run the plan with a fresh quote |
| Official MCP, read-only tools, for personal analysis: screener, economic calendar, news, quotes and OHLCV | Fits for analysis. Use transiently to answer the user's own request. Do not save the data to files or memory |
| Claude drafts Pine Script indicators for levels, sessions and the confluence checklist that the user saves in his own account | Fits. The user reviews and saves the script |
| TradingView data as the live quote or the freshness cross-check | Only if the response notice says real-time for that symbol. Otherwise it is DELAYED: analysis only |
| Alerts or webhooks that place orders, or any alert-to-order bot | No. Against TradingView's terms for the MCP and its data licence, and against our rule that every order has the user's yes |
| Committing or publishing TradingView data in this repository | No. The repository is public. Keep raw TradingView data out of files, memory and commits. Record only the user's own trades and plan decisions |

## 5. Integration design (recommended)

1. **Layer 1, the human chart layer.** TradingView is where the user looks at
   the market the way a trader does. The multi-timeframe workflow in
   `context/MULTI_TIMEFRAME.md` maps onto TradingView layouts: weekly, daily,
   4 hour, 1 hour, 15 minute, 5 minute. The user adds the levels. Claude's plan
   card lists exactly which levels and values to mark.
2. **Layer 2, official MCP, read-only.** Connect it only when the user chooses,
   with write tools not used (no alerts, scripts or paper orders created
   without the user's yes, each time). Use for screener, calendar, news and a
   second look at quotes and history. Tag every figure TV-DELAYED or TV-REALTIME
   by the notice field.
3. **Layer 3, alerts to the human.** For each plan Claude proposes the alert
   prices (trigger, stop zone, target zone, invalidation) for the user to set
   in TradingView. When one fires, the user tells Claude. Claude re-runs
   `python3 scripts/datacheck.py` against the MT5 feed, then confirms or
   cancels the plan. No webhook, no automation.
4. **Execution and primary quotes stay with the broker platform** (MT5 demo
   feed, see `research/tooling/LIVE_FEEDS.md`). TradingView is the analysis and
   cross-check surface.
5. **Track it.** Add `tradingview_levels` and `tv_screener` as method names in
   `memory/method_scorecard.csv` so we learn whether they help.

## 6. What the user would need

A TradingView account on a paid plan (which one depends on how many MCP calls a
day and which exchange data he wants: an AI subscription raises the MCP limit to
500 a day). Two-factor authentication on the account. In the Claude app,
Settings, Connectors, search for TradingView and connect (login and permission
prompts are the user's own). For Claude Code the docs give an `mcp add` command
for the TradingView MCP URL. Nothing here was done.

## 7. Open questions for the user

Which TradingView plan he has or will buy (free or paid), and whether the
chart layer plus alerts is enough or he wants the MCP too. The community MCP
servers are not recommended unless he accepts the terms risk.
