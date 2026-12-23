---
name: CONFLUENCE_SCORING
description: Combine independent analysis methods into a confluence score, with confidence only from tracked results
---

# Confluence scoring and honest confidence

Authority level: 3 (risk and decision discipline). It can only add
conditions. It cannot unblock a trade that the risk gate blocks.

## Why

One indicator is easy to fool. Several independent reads agreeing is better
evidence than one, if they are truly independent. Indicators computed from the
same prices are correlated, so five oscillators are one vote, not five.

## Step 1: vote by family

Use the families in METHODS_CATALOG.md. Per family, take at most one vote, by
the best-fitting method for this market and timeframe:

| family | vote |
| --- | --- |
| trend | aligned, against, neutral |
| momentum | same |
| structure and levels | same (is entry at a level with room to the next?) |
| volume and order flow | same |
| volatility | same (is the stop sensible, is the range expanding with the move?) |
| patterns and waves | same |
| context, sentiment, macro | same |

Rules: a vote must cite the specific reading (value, level, time). If data is
unavailable for a family, the vote is `neutral` with the note "no data".

## Step 2: score

```
score        = aligned families - against families
assessed     = families with a non-neutral vote
```

Minimum to propose a trade (a starting rule, to be tuned from tracked data):
at least 3 aligned families, no more than 1 against, and no vetoes.

Vetoes (any one means no trade, whatever the score): risk gate BLOCK, an
earnings or high impact event inside the holding window, spread or liquidity
failure, data stale or unverifiable, daily loss limit used, the setup invalid
against the plan card rules, the timeframe alignment gate in
MULTI_TIMEFRAME.md failing.

## Step 3: confidence, only from records

Claude never states a probability of success from feeling. It states:

```
Confluence: 4 aligned, 1 neutral, 1 against (families listed)
Tracked record for this setup and method set (paper): n=__, hit __% (95% CI __ to __), mean R __
or: NO TRACKED DATA, so no confidence number. Treat as an unproven idea.
```

`python3 scripts/scorecard.py` gives each method's record from
`memory/method_scorecard.csv`. Under 30 trades, a record is "too few to
conclude". A high score is a description of agreement, not a probability.

Target accuracy: no method or combination will reach certainty. Any claim of
80 or 90 percent must be supported by a tracked sample large enough that the
interval's lower end is still above the break-even win rate for the reward to
risk used (see CAPITAL_AND_GROWTH.md). Few day-trading approaches reach that
after costs, and research on retail day traders is sobering (see
`research/KNOWLEDGE_SOURCES.md`). Hit rate alone also misleads: a 40% hit rate
with 3R winners can beat a 70% hit rate with small winners. Track mean R too.

## Step 4: record every trade for learning

After each closed paper or live trade, append one row per method family used
to `memory/method_scorecard.csv`: trade id, date, mode, market, symbol,
direction, method, vote (aligned, against or neutral at plan time), outcome,
R multiple. Record the votes from the plan card as written before the trade,
never reconstructed afterwards. Also record trades that were skipped by
score as a note in `memory/trading_journal.md`, to learn about the rule itself.

## Step 5: improve without fooling ourselves

- Do not change the minimum score or drop a method from one trade.
- Review the scorecard monthly. A method needs at least 30 trades before
  being weighted differently, and 100 before being trusted.
- Compare against the base rate: a method adds value only if trades where
  it was aligned do better than trades where it was against or neutral.
- Beware multiple testing: the more methods and combinations compared, the
  more likely one looks good by luck. Keep the count in the experiment record.
- Paper and live records stay separate.
- Out-of-sample: decide the rules, then collect new trades to judge them.

## Output on the plan card

Add to the plan card in TRADE_PLAN_WORKFLOW.md: the vote table (family,
method, reading, vote), the score, the vetoes checked, and the tracked
record line from Step 3.
