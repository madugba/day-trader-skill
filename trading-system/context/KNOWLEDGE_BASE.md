---
name: KNOWLEDGE_BASE
description: Source register, glossary, verified facts about the pack, and open research questions
---

# Knowledge base

Authority level: 4 (knowledge). This is the place to add sourced facts. Every
entry has a source and a status. Do not add a claim without one.

## How to add knowledge

1. Add a row to the source register with a stable ID (S-number).
2. State the claim in one sentence, with the tier (T1 to T4, see
   TRADING_PHILOSOPHY.md) and the S-number.
3. If the claim changes a rule, strategy, or limit, do not edit those files
   directly. Follow the conflict procedure in `context/README.md`.
4. Mark anything you have not re-read in this session as "recalled".

## Source register

Status "recalled" means written from memory of the publication, not
re-opened. Re-check before relying on it for anything beyond orientation.

| ID | source | used for | status |
| --- | --- | --- | --- |
| S1 | Barber, Lee, Liu, Odean (2014), "The cross-section of speculator skill: Evidence from day trading", Journal of Financial Markets. Taiwan data. | Most day traders lose; few are persistently profitable | recalled |
| S2 | Chague, De-Losso, Giovannetti (2020), "Day Trading for a Living?", SSRN. Brazilian equity index futures. | Very few persistent day traders earn more than a minimum wage | recalled |
| S3 | Gao, Han, Li, Zhou (2018), "Market intraday momentum", Journal of Financial Economics. | First-half-hour returns can predict last-half-hour returns on index products (T2) | recalled |
| S4 | Zarattini, Barbon, Aziz (2024), "A Profitable Day Trading Strategy For The U.S. Equity Market", SSRN. | A published opening-range-breakout study on "stocks in play" (T2, source of hypotheses only) | recalled |
| S5 | NYSE hours and holiday calendar, nyse.com/markets/hours-calendars | Session times, holidays, early closes | the pack cites it as read 2026-10-13; re-check for each year |
| S6 | Nasdaq trading schedule and closing cross documentation | Opening and closing cross, extended hours | recalled; verify |
| S7 | FINRA Rule 4210 and the pattern day trader rules; the repo README cites FINRA Regulatory Notice 26-10 (effective June 4, 2026, phase-in to October 20, 2027) | Whether a broker applies a day-trading minimum | taken from the repo README, not independently verified here; confirm with the broker |
| S8 | SEC and exchange pages on Limit Up-Limit Down and market-wide circuit breakers | Halts and pauses | recalled; verify thresholds |
| S9 | SEC EDGAR (data.sec.gov, company filings), used by `/trader-news` and `/trader-analyst` | Filings, XBRL company facts | tool-verified at run time |
| S10 | github.com/alpacahq/alpaca-mcp-server, referenced by `/trader-broker` | Broker connector setup | the skill says it was checked on 2026-10-20 (v2.4.0); re-check before setup |
| S11 | The pack's own tests and fixtures (`tests/`) | What the tools actually do | run in the audit, see below |

## Glossary

| term | meaning |
| --- | --- |
| R | The planned risk of a trade, entry minus stop, per share. A "2R" target is twice the risk away. |
| Expectancy | Average result per trade, in R or currency, over many trades. |
| Opening range (OR) | High and low of the first N minutes (15 by default). |
| ORB | Opening range breakout. |
| ATR | Average true range. |
| VWAP | Volume-weighted average price for the session. |
| Bracket order | An entry with an attached stop-loss and take-profit. |
| Fingerprint | The tool's hash of an exact order, so a verdict only applies to that order. |
| PASS / BLOCK | `/trader-risk` verdicts. |
| Paper trading | Simulated trading on a broker's paper account. |
| Slippage | Difference between the planned price and the fill. |
| Gap | Difference between the previous close and the next open. |
| LULD | Limit Up-Limit Down trading bands and pauses. |
| Stock in play | A stock with a catalyst and unusually high relative volume (informal term used in S4). |
| Unvalidated | A strategy without adequate recorded evidence (see STRATEGIES.md). |

## Verified facts about the pack (from the audit, 2026-12-22)

- 11 skills at the repository root, each with a `SKILL.md` and Python
  standard-library tools (Python 3.8 or newer, no pip installs).
- The tools read and write `trader/` relative to the current working
  directory, so the working directory must be the trading-system folder.
- The offline test suite has 315 tests. On 2026-12-22 one failed:
  `test_entry.Network.test_still_busy_is_one_plain_error`. The cause is
  clock-dependent, not a regression: the test pins the date 2026-10-19 and
  the code now correctly refuses it because Yahoo keeps 5-minute bars for
  about 60 days. Treat it as a pre-existing date-dependent test, and do not
  hide it. (If the date is pinned back to October 2026 the test is expected
  to pass; this was not run because no clock-faking tool was used.)
- Missing config keys fall back to the pack author's defaults, and a `null`
  or `0` limit disables its check (tested with `/trader-budget` and
  `/trader-risk`). See RISK_MANAGEMENT.md.
- Time Machine history exists only for the `orb` setup.
- No skill computes VWAP, EMA, MACD, relative strength, or a volume profile.
- `/trader-entry` times only `orb` and `level` setups; there are no flag,
  bounce, momentum or short setups to time.
- Alerts and risk calendars cover 2026 and 2027 only.

## Open research questions

Record each as a one-liner, with an owner and a status.

- Does the ORB rule in this pack show positive expectancy after costs on the
  user's own watchlist? (Needs a registered experiment and a sample.)
- Does relative volume at the trigger improve ORB outcomes? (Test with
  `--min-volume-x` on a pre-registered grid, not by tuning.)
- Which market regimes break ORB most? (Needs regime labels in the journal.)
- How much worse than planned are real stop fills for the user's stocks?
  (Needs recorded fills.)

## Hierarchy of evidence for this file

1. Output of a tool run in this session or a recorded journal entry.
2. A primary source (exchange, regulator, filing, academic paper) that was
   opened.
3. A secondary source that was opened.
4. Recalled knowledge, labelled "recalled".
5. Anything else is an unverified opinion and does not go in this file.
