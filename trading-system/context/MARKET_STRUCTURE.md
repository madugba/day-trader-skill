---
name: MARKET_STRUCTURE
description: US equity session phases, time zones, indices, sectors, liquidity, volatility regimes, halts, calendar risk
---

# Market structure

Authority level: 4 (knowledge). Established mechanics (T1) unless marked T2.
Exchange rules change: anything marked "verify" must be checked against the
exchange or broker before being relied on. Times are US Eastern (ET) unless
stated. ET means EST (UTC-5) in winter and EDT (UTC-4) in summer.

## US equity trading day (ET)

| phase | time (ET) | what happens | trading implications |
| --- | --- | --- | --- |
| Overnight / early pre-market | broker-dependent, some from 4:00 or earlier | Very thin. News (earnings, guidance) is first priced here. | Wide spreads, large moves on little volume. Prices are not representative. |
| Pre-market | 4:00 to 9:30 | Extended-hours session on Nasdaq and NYSE venues (broker access varies, many brokers start at 4:00 or later). Gap sizes form here. | Use for catalyst and gap context, not for entries by default. Limit orders only. |
| Opening auction | 9:30 | The opening cross on Nasdaq and the opening auction on NYSE set the official open for the stock. | The 9:30 bar carries the auction and is not typical. |
| First 15 to 30 minutes | 9:30 to 10:00 | The highest volume and volatility of the day. The opening range is set here. | Information-rich, also the hardest to trade well. The tools block entries before 9:45 by default. |
| Morning trend window | about 10:00 to 11:30 | Often the cleanest directional moves. Europe is still open. | Many intraday setups are best observed here (T3). |
| Midday lull | about 11:30 to 14:00 | Volume and range typically fall. European markets close. | More false breakouts and chop (T2 pattern, common observation). |
| Afternoon / power hour | about 14:00 to 16:00 | Volume rises into the close; economic announcements (such as FOMC at 2:00 PM) land here. | Setup quality varies. Flat-by time defaults to 15:55. |
| Closing auction | 16:00 | Closing cross. Imbalances are published before it. Market-on-close orders must be in about 15:50 (verify cutoffs on NYSE and Nasdaq). | Big prints at the close. Avoid being a market-on-close participant by accident. |
| After-hours | 16:00 to 20:00 | Extended-hours. Earnings reports often drop at 16:00 or after. | Overnight gap risk begins here for anything held. |

The regular session is 9:30 to 16:00 ET. Early closes at 13:00 ET (day after
Thanksgiving, Christmas Eve in some years) move the later entry cutoff and the flat-by time earlier (the earliest-entry time stays 09:45);
the tools handle 2026 and 2027 only (see SKILL_COORDINATION.md).

## Time zones and conversion

Rule: US Eastern is the reference. Convert from ET, never from memory of
"it opens at 2:30 in Europe".

| zone | normal offset to ET | 9:30 ET open | 16:00 ET close |
| --- | --- | --- | --- |
| UTC | ET + 5h (EST) or ET + 4h (EDT) | 14:30 (EST) / 13:30 (EDT) | 21:00 (EST) / 20:00 (EDT) |
| London (GMT/BST) | ET + 5h, both change in sync most of the year | 14:30 | 21:00 |
| Central Europe (CET/CEST) | ET + 6h, both change in sync most of the year | 15:30 | 22:00 |
| West Africa (WAT, UTC+1, no DST) | EST: ET + 6h; EDT: ET + 5h | 15:30 (EST) / 14:30 (EDT) | 22:00 (EST) / 21:00 (EDT) |
| Tokyo (JST, UTC+9, no DST) | EST: ET + 14h; EDT: ET + 13h | 23:30 (EST) / 22:30 (EDT) | 06:00 (EST) / 05:00 (EDT) next day |

Pitfalls:

- **The US and Europe change clocks on different dates.** The US starts DST on
  the second Sunday of March and ends it on the first Sunday of November.
  The UK and EU start on the last Sunday of March and end on the last Sunday
  of October. In the weeks in between, the ET offset to London and Central
  Europe is one hour smaller (for example the US open is 13:30 London time,
  14:30 Central Europe, instead of 14:30 and 15:30).
- Zones with no DST (West Africa, Japan, many others) shift against ET twice
  a year.
- The tools compute New York time themselves (including daylight saving)
  from the clock, not from the computer's zone. Claude should state times in
  ET and, once the user's time zone is set in USER_PROFILE.md, also in theirs.
  Until it is set (`<<SET: user time zone>>`), Claude uses ET only and asks.
- Always say the date with the time when the day boundary is crossed for the
  user (late-evening local time may be the same ET trading day).

## European and US session relationship

- London opens 08:00 local, Frankfurt 09:00 CET. The overlap of Europe's
  open hours and the US session is roughly 9:30 to 11:30 ET, when both are
  active; it is one of the more liquid windows for FX and for ADRs of
  European companies (T2).
- European moves into the US open (index futures and the DAX/FTSE) provide
  context for the first minutes of US trading. It is context, not a signal.
- Many European shares trade as ADRs in the US. The ADR often follows the
  home-market price plus FX, with a lag, and can trade thinly after Europe
  closes (about 11:30 ET).
- Asia closes before the US opens. Its direction (T2) is a weak prior for
  the US open, not a rule.

## Indices and the market regime

- **S&P 500, Nasdaq-100, Dow, Russell 2000:** large cap, large cap
  growth/tech, price-weighted large cap, small cap. Use ETFs or futures for
  the intraday read. Many day-trading stocks are small/mid cap, so check the
  Russell and the sector too.
- **VIX:** implied volatility on the S&P 500. A regime indicator, not a
  timing tool. High and rising VIX means wider ranges, larger stops, smaller
  size, more gaps.
- **Breadth:** how many stocks participate (for example advancing vs.
  declining issues). A rally led by few names is less supportive for
  broad-based setups.
- **Futures:** equity index futures trade nearly around the clock on
  weekdays (a daily maintenance break around 17:00 to 18:00 ET), and set the
  tone for the pre-market. The index cash open is 9:30.

Regime labels Claude uses, as judgments with a one-line evidence note:

| regime | evidence | implication |
| --- | --- | --- |
| Trend up/down | Higher highs and lows (or the reverse) on the index; price on one side of VWAP most of the session | Trend-continuation setups are less likely to fail; fading is dangerous |
| Range / chop | Index oscillates around VWAP, failed breaks | Breakout setups fail more often; reduce or stand aside |
| Volatility expansion | ATR above its recent average, wide opening range, gaps | Wider stops, smaller size |
| Volatility contraction | Narrow range, low volume | Breakouts can be real or false; patience |
| Event/shock | Fed, CPI, geopolitical news, circuit breaker | Stand aside until it settles |

Regime labels are always recorded in the journal as the user and Claude saw
them at the time, so later review can test whether they meant anything.

## Sector rotation and relative strength

- Sectors (the 11 GICS sectors) lead and lag. Rotation can be visible
  intraday through sector ETFs relative to the index.
- **Relative strength (RS):** the stock's return today vs. the index and its
  sector. A long setup in a stock that is falling relative to its sector is
  fighting the tape. Compute RS from sourced prices; no skill reports it
  today (see Gaps in SKILL_COORDINATION.md).
- Stocks inside the same sector are correlated; two longs in one sector are
  often one bet.

## Liquidity

- **Spread** (ask minus bid): the cost of immediacy. A wide spread makes a
  tight stop unusable because the stop triggers on the spread.
- **Depth and volume:** a position that is a large share of typical volume
  cannot exit at the stop price.
- **Float and market cap:** very low float stocks spike and halt.
- Tool filters: `--min-price`, `--min-volume`. The user sets their own
  floors in USER_PROFILE.md.

## Volatility regimes

Realized volatility clusters (T2, well documented): volatile periods follow
volatile periods. A practical use: scale expected move and stop distance to
recent ATR instead of using fixed dollar amounts. Compare today's range to
the recent average range for context.

## Volume profile

Volume by price shows where trading concentrated: the high-volume node
(point of control) tends to act as a reference level; low-volume areas are
crossed quickly (T2 hypothesis, commonly used, weak formal evidence). No
skill computes a volume profile today.

## Trading halts and circuit breakers (T1, verify current thresholds)

- **Limit Up-Limit Down (LULD):** single-stock price bands around a
  reference price; when a stock hits its band and stays there it enters a
  trading pause of about five minutes. Band widths depend on the stock's
  tier and price and widen near the open and close.
- **News halts:** a halt pending news can last any time and a stock can
  reopen far from its last price. Stops do not execute during a halt.
- **Market-wide circuit breakers:** trigger on S&P 500 declines of 7 %, 13 %
  and 20 % from the prior close; the first two pause trading for 15 minutes
  if they happen before 15:25 ET, the third ends trading for the day.
- **Short sale restriction (Rule 201):** after a stock falls 10 % from the
  prior close, short selling is restricted for the rest of that day and the
  next. Relevant only if shorts are ever enabled.

## Gaps

- A gap is a difference between the previous close and the next open.
  Measure it in percent and in ATRs.
- Common causes: earnings, news, overnight index moves, analyst actions.
- "Gaps fill" is a folk rule. Some gaps fill, many do not; it depends on
  the cause. Treat as a hypothesis (T3) that needs recorded evidence.
- Gap risk is the main reason stops are not guaranteed. See
  RISK_MANAGEMENT.md.

## Scheduled calendar risk

Check these before the open and before entries. Times are ET and typical;
confirm each date from an official calendar.

| event | typical time | why it matters |
| --- | --- | --- |
| Jobs report | 8:30, first Friday of the month typically | Large index and rates moves at the open |
| CPI, PPI, retail sales, GDP | 8:30 | Same |
| ISM, consumer confidence, JOLTS | 10:00 | Moves the first hour |
| FOMC rate decision | 14:00, press conference about 14:30 | Intraday volatility spike |
| FOMC minutes | 14:00, three weeks after the meeting typically | Smaller |
| Earnings | Before the open (about 6:00 to 8:00) or after the close (about 16:00 to 17:00) | Largest single-stock gap risk |
| Monthly options expiration | third Friday | Pinning, volume |
| Quarterly "triple witching" | third Friday of March, June, September, December | Elevated volume into the close |
| Index rebalances | usually announced in advance, effective at the close | Closing-auction volume |
| Holidays and early closes | see NYSE calendar | Shorter sessions, thin liquidity |

The pack's own calendar (in `/trader-alerts` and `/trader-risk`) covers NYSE
holidays and early closes for 2026 and 2027 only.

## Sources to verify against

See KNOWLEDGE_BASE.md, source register S5 to S8 (exchange and regulator
pages). Where a value above says "verify", do so before relying on it for a
real decision.
