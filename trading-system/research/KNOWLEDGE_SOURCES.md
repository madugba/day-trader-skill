---
name: KNOWLEDGE_SOURCES
description: Where the persona's knowledge comes from: papers, books, expert video, with evidence tiers and rules
---

# Knowledge sources

Date: 2026-12-23. Status: open. Authority level 5 (research).
The citations below are recalled from memory by Claude, not re-opened in this
session. Treat each as "verify before quoting": check title, year and finding
against the source. Evidence tiers: T1 established mechanics, T2 published
research, T3 practitioner heuristic, T4 opinion or unverified claim.

## Research papers (T2)

| source | what it is useful for | caution |
| --- | --- | --- |
| Brock, Lakonishok and LeBaron (1992), "Simple Technical Trading Rules and the Stochastic Properties of Stock Returns", Journal of Finance | Early evidence that moving average and range-break rules had some predictive power on old index data | Old data, before modern costs and competition |
| Lo, Mamaysky and Wang (2000), "Foundations of Technical Analysis", Journal of Finance | Computational pattern recognition: some patterns carry incremental information | Statistical, not a trading system after costs |
| Osler (2000), "Support for Resistance: Technical Analysis and Intraday Exchange Rates", FRBNY Economic Policy Review | Published support and resistance levels in forex predicted interruptions of intraday trends | Forex, older data |
| Park and Irwin (2007), "What Do We Know About the Profitability of Technical Analysis?", Journal of Economic Surveys | Survey: results mixed, profits shrank after the 1990s in many markets | Data-snooping and cost issues are central |
| Menkhoff and Taylor (2007), "The Obstinate Passion of Foreign Exchange Professionals: Technical Analysis", Journal of Economic Literature | How forex professionals use technical analysis | A review, not a test of one method |
| Barber, Lee, Liu and Odean (2014), "The Cross-Section of Speculator Skill: Evidence from Day Trading", Journal of Financial Markets | In Taiwan data a very small share of day traders was reliably profitable | One market and period, same direction as other studies |
| Chague, De-Losso and Giovannetti (2020), "Day Trading for a Living?" | Brazil futures: most who persisted for a long time lost money | One market |
| Harris (2003), "Trading and Exchanges", Oxford University Press (book, also a primary reference for market microstructure) | Order types, liquidity, who trades and why | Textbook level |

What this means: published evidence supports caution. Methods can contain
information, but after costs few day traders keep an edge. This is the reason
for the paper-first stage and the scorecard. Claude states this when asked
about odds. It is not a reason to say day trading cannot work: it is a reason to
demand tracked results.

## Books (T3 unless they cite research)

| book | use |
| --- | --- |
| Murphy, Technical Analysis of the Financial Markets | Broad reference on charting, trend, patterns, indicators, intermarket |
| Nison, Japanese Candlestick Charting Techniques | Candlestick vocabulary |
| Dalton, Jones and Dalton, Mind Over Markets, and Steidlmayer's work | Market profile and auction theory |
| Wyckoff method texts (for example Pruden, The Three Skills of Top Trading, and Hank Pruden's Wyckoff writings) | Accumulation, distribution, supply and demand |
| Aronson, Evidence-Based Technical Analysis | How to test methods and avoid data snooping |
| Grimes, The Art and Science of Technical Analysis | Statistical treatment of price patterns |
| Elder, Trading for a Living | Process, risk and psychology |
| Douglas, Trading in the Zone | Psychology and discipline |
| Tharp, Trade Your Way to Financial Freedom | Expectancy, R multiples, position sizing |
| Schwager, Market Wizards series | Practitioner interviews: stories, not evidence (survivorship bias) |
| Pring, Technical Analysis Explained | Momentum and cycles reference |

## Exchange, regulator and data primary sources (T1)

Exchange rule books and notices (NYSE, Nasdaq, CME), SEC and FINRA rules and
investor bulletins, central bank calendars and statements, SEC EDGAR filings,
broker documentation. Prefer these for any rule or number.

## Expert video and written commentary (T3 or T4)

Expert market analysis videos, webinars and posts can teach vocabulary, ideas
and how experienced traders reason. Rules for using them:

1. They are opinion until tested. Record an idea as a hypothesis in
   `memory/strategy_experiments.md`, with the source and date, never as a rule.
2. Prefer sources that publish full trade records, state risk, and show losses.
   Distrust income claims, signal selling and courses sold to the viewer.
3. Use a transcript where one is available (the user can paste one or supply a
   file). Claude cannot play or watch video. From this environment, video sites
   are not reachable, so Claude works from pasted transcripts and written
   summaries and says so.
4. Quote nothing as fact from a video. Extract: the claim, the conditions, the
   evidence shown, and what would test it.
5. Test it: define it exactly, backtest with the hygiene in
   `research/README.md`, then paper trade and track it in the scorecard.

## Keeping this list honest

When a source is used in a decision, add its date and what was taken from it to
`context/KNOWLEDGE_BASE.md` (source register). Remove or downgrade a source
that fails a check. Add new papers as they are found, with the tier.
