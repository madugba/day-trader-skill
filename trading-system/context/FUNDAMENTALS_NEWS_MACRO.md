---
name: FUNDAMENTALS_NEWS_MACRO
description: Fundamentals, earnings, news, and macro drivers across equities, forex and crypto, and how to use them
---

# Fundamentals, news and macro drivers

Authority level: 4 (knowledge). Times are ET. Dates of releases change: get
the calendar from a current source each week and cite it.

## How fundamentals matter to a day trader

Fundamentals set the stage, the catalyst starts the move, the tape decides
the entry. For intraday trades the useful fundamentals are the ones that
change what other people will do today:

- Earnings and guidance surprises (versus consensus and the whisper).
- Float, short interest, days to cover (squeeze fuel, T2, verify data source).
- Analyst rating or target changes, index inclusions, buybacks, offerings
  and dilution, lockup expiries.
- Balance sheet stress (going concern, debt maturities) for small caps.
- Sector read-throughs: a peer's earnings moves related stocks.
- Filings: 8-K (events), Form 4 (insider trades), 13F (lagging fund holdings,
  45 days late, not a timing signal). `/trader-analyst` reads SEC data.

## Earnings

Earnings inside a trade is a stop-and-ask by rule. Implied move from options
gives the market's expected range. Gaps through stops are common (stop is not
a guaranteed fill). After earnings the day-two behaviour is often a better
trade than the gap.

## News: how to rank it

| tier | examples | usual effect |
| --- | --- | --- |
| Hard, scheduled | central bank decision, CPI, jobs, earnings | repricing within seconds, spreads widen |
| Hard, unscheduled | FDA decision, merger, guidance cut, halt, indictment | gap and halt risk |
| Soft | upgrade, product news, conference commentary | moves with volume, fades more often |
| Rumour, social | unconfirmed posts | trade nothing on it alone |

Check: who said it, when, is it new, is it priced in already (did the stock
run up first)? "Buy the rumour, sell the news" is a pattern (T3), not a law.

## US macro calendar (typical, verify each date)

| release | typical time (ET) | why it matters |
| --- | --- | --- |
| Jobs report (nonfarm payrolls) | first Friday, 8:30 | biggest scheduled mover for USD, yields, indices |
| CPI and PPI | monthly, 8:30 | inflation path, rates, growth stocks |
| Fed decision and press conference | 8 meetings a year, 14:00 and 14:30 | rates, dollar, everything |
| FOMC minutes | three weeks after | policy tone |
| Retail sales, GDP, PCE | monthly or quarterly, 8:30 | growth and inflation |
| Jobless claims | Thursdays, 8:30 | weekly labour read |
| ISM, consumer sentiment | 10:00 | activity surveys |
| Treasury auctions | various | yields |
| Options expiry (monthly, quarterly "witching") | third Friday | pinning and volume spikes, index rebalances |

Outside the US: ECB, BoE, BoJ decisions and eurozone and UK data drive forex
pairs and the European session.

## Drivers by market

- **Equities:** earnings, rates, sector flows, index futures, volatility
  index, oil, credit spreads, big-tech weight in the indices.
- **Forex:** interest rate differentials and expectations, central bank
  tone, inflation and jobs data, risk sentiment (risk-on weakens USD/JPY
  funding currencies such as JPY, CHF sometimes), commodity prices for CAD,
  AUD, NOK, geopolitics.
- **Crypto:** liquidity and rates, bitcoin dominance, ETF flows, exchange
  and regulatory events, token unlocks, hacks, stablecoin health, funding
  rates and liquidations on perpetuals, weekend thinness.
- **Futures and indices:** overnight session, economic data, index
  rebalances, rolls, options gamma levels.

## Correlations to keep in mind (T2, they change)

USD against gold and risk assets, yields against growth stocks, oil against
energy and CAD, bitcoin against Nasdaq in risk-off days, VIX against index.
Check the current relationship in recent data before using one.

## Using news safely

1. Get the headline from a source with a timestamp, ideally the primary one.
2. Ask what is new, and who must now trade.
3. Check price and volume reaction. No reaction to big news means priced in.
4. Never trade a headline in the first seconds. Wait for the spread to settle.
5. Record what the news was and how price reacted in `memory/market_observations.md`.
