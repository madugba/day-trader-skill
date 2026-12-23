---
name: CAPITAL_AND_GROWTH
description: Derive risk per trade, size, stop, target, loss limits and a growth plan from the user's capital
---

# Capital, risk and growth

Authority level: 3 (risk management). Claude proposes every number in this
file from the user's capital. The user confirms them. Nothing here supplies
a capital figure: the amount comes only from the user. Until it is set, Claude
works in percentages and R multiples, and asks. Limits live in
`trader/config.json` (template: `config/trader.config.template.json`), and
changes are logged in `memory/decision_history.md`.

R means the amount risked on one trade if the stop fills at its price.
Conventions below are T2 or T3: widely used, not proofs. They are starting
points to confirm, not promises.

## 1. Ask first

Capital to be used for this account (only money the user can afford to lose),
market and broker, account type (cash or margin), country and any day trading
rule (PDT, verify in ORDER_FLOW_AND_ORDER_TYPES.md), time available in the
session, and the goal (income, growth, learning). Capital that is needed for
rent or bills is not trading capital.

## 2. Proposed parameters as a function of capital C

| parameter | proposal | rule of thumb and reason |
| --- | --- | --- |
| Risk per trade (R) | 0.5% of C while on paper and in the first live stage. Up to 1% after a validated record. Never above 2%. | A losing streak of 10 at 0.5% costs about 5%, survivable. At 2% it costs about 18%. |
| Max daily loss | 3 R (1.5% of C at 0.5% R) | Stops a bad day becoming a bad week. Hit it: done for the day. |
| Max weekly loss | 6 R | Hit it: no new trades until a review is written. |
| Drawdown pause | 10% of C below the peak | Stop trading, review, return at half size. |
| Max trades per day | 3 | Fewer, better. Overtrading is a cost. |
| Max position size | 25% of C for a cash account, with the cash buffer kept | Prevents one name being the account. |
| Cash buffer | 10% of C | Room for error and fees. |
| Min reward to risk | 2.0 (never below the config minimum) | Win rate needed falls as R rises: see section 5. |
| Stop distance | At the invalidation level plus a buffer, checked against recent volatility (ATR) | A stop inside normal noise gets hit for nothing. If the right stop makes the size too small to be worth the costs, skip the trade. |
| Costs | Subtract spread, fees and expected slippage from reward and add them to risk | Small accounts lose edge to costs first. |

Small accounts: if 0.5% of C is a few dollars, fees and spread can eat the
edge and the per-share dollar risk is tiny. Say so, and prefer fewer trades,
liquid names, limit orders, and paper trading to build skill first. Under a
pattern day trader rule, a cash account avoids the 25,000 USD requirement but
limits trading to settled cash (verify with the broker).

## 3. Position sizing for one trade

```
risk_dollars   = C x risk_pct
stop_distance  = entry - stop           (long)   [short: stop - entry]
shares         = floor(risk_dollars / stop_distance)
position_value = shares x entry
if position_value > max position (or > buying power): shares = floor(cap / entry)
real risk      = shares x stop_distance (smaller when a cap binds)
target         = entry + R_multiple x stop_distance
```

Report three loss numbers (see RISK_MANAGEMENT.md): planned loss if the
stop fills at its price, potential real loss with a slippage allowance (name
the allowance: at least the spread, more in fast or thin names), and, after
the trade, the actual realized loss.

Illustration only (a made-up 10,000 USD account, not the user's): risk 0.5% =
50 USD. Entry 50.00, stop 49.50, distance 0.50, so 100 shares and a 5,000 USD
position. A 25% cap is 2,500 USD, so the cap binds: 50 shares, real planned
risk 25 USD. Target at 2R is 51.00: planned gain 50 USD, planned loss 25 USD,
before costs. If the daily limit is 3R of the intended risk, one such loss
uses a fraction of it.

## 4. Stops and targets

- Stop at the thesis invalidation: below the swing low, the opening range
  low, the VWAP reclaim failure, or a volatility multiple (ATR), whichever is
  structural and sensible for the setup. Never widen it after entry.
- Targets at real levels: prior day high or low, premarket extremes, round
  numbers, measured moves, the next supply or demand area. Prefer at least
  1.5R to the first target and 2R or more to the second.
- Scale plan options: take part at 1R and move the stop to break-even only if
  the structure supports it, or hold the full size to the target. Moving a stop
  to break-even can also cut winners: choose per setup and record the result.
- A time stop: if the trade has not worked by a set time, exit.
- Flat by the configured time. No day trade held into events or overnight
  without the user's explicit yes.

## 5. Mathematics Claude uses

- Break-even win rate = 1 / (1 + R). At 1R it is 50%, at 2R about 33%, at 3R
  25%, before costs.
- Expectancy per trade in R = (win rate x average win in R) minus (loss rate x
  average loss in R), after costs. Positive expectancy is needed and it must
  come from a tested sample, not hope.
- Recovery from drawdown is asymmetric: down 10% needs +11.1%, 20% needs 25%,
  30% needs 42.9%, 50% needs 100%.
- Risk of ruin falls sharply with smaller risk per trade and positive
  expectancy. Do not raise risk to recover losses.
- Growth compounds slowly and unevenly. Expected growth per trade is
  expectancy times risk fraction. Results vary widely around it.

## 6. Capital growth plan (process targets, not profit promises)

Claude will not set or promise a return target ("double in a month"). Returns
are an outcome. The plan is staged by evidence, and a stage is passed only
when the user agrees.

| stage | what | requirement to move on |
| --- | --- | --- |
| 0. Paper | All trades on paper, full journal, rules followed | At least 50 to 100 logged trades, rules followed on nearly all, positive expectancy after costs, max drawdown within the limit, user feels calm about the losses |
| 1. Live, tiny | 0.25% risk per trade, live enabled by the user in words | Several weeks, 30 or more live trades, results close to paper, no rule breaches |
| 2. Live, standard | 0.5% risk | Continued positive expectancy and discipline over a longer period |
| 3. Live, scaled | Up to 1%, rarely beyond | Reviewed monthly. Reduce size after a drawdown rather than increase it |

Growth rule: risk is a percent of current capital. It rises with capital and
falls with it. Withdraw profits on a schedule if income is the goal.
Reduce size, not just stop, when out of form or after a drawdown breach.

## 7. What Claude proposes in each plan card

Every plan card (TRADE_PLAN_WORKFLOW.md) shows the capital used, risk percent
and dollars, shares, planned loss, potential real loss, targets with planned
gains, reward to risk, daily loss used and left, and trades left. If any
input is missing it says which.

## 8. Confirmation and logging

Claude writes proposed numbers to the user in words and a table. The user
confirms or edits. Only then are they placed in `trader/config.json` (at the
user's request), `STATUS` in `USER_PROFILE.md` is changed, and the change is
logged. Live trading stays off until the user turns it on explicitly.
