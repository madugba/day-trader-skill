---
name: RISK_MANAGEMENT
description: Risk framework, mandatory limits, loss definitions, and where personal values live
---

# Risk management

Authority level: 3. Non-negotiable. Read before any sizing, any risk check, and
any discussion of a trade's merits.

## How numbers are handled

- **No personal value is assumed here.** The account size, the loss limits,
  and the trade counts are set by the user in `trader/config.json` (the file
  the tools enforce) and described in USER_PROFILE.md. This file defines the
  rules and where each value lives; it does not choose the values.
- Each number lives in exactly one place: `trader/config.json`. This file
  and USER_PROFILE.md refer to it and do not copy it, so they cannot drift.
- Placeholders in this repository look like `<<SET: ...>>`. Any `<<SET`
  still present where a value is needed means "unconfigured": stop and ask.

### Why a preflight is required (an audited finding)

The skills treat a missing or empty (`null` or `0`) limit as "no limit":

- Missing keys in `trader/config.json` silently fall back to the pack
  author's defaults (for example a $50 max loss, a $150 daily limit, 3
  trades a day). Those defaults are not the user's choices.
- A `null` or `0` limit in `trader/config.json` disables that check instead
  of blocking. This was tested: with `max_loss_per_trade_usd` set to null or
  to 0, `/trader-budget` and `/trader-risk` both passed an order whose loss at
  the stop was above any sensible limit.

So an unconfigured file is not safe by itself. Before any sizing or risk
check, run:

```bash
python3 scripts/preflight.py
```

It exits non-zero and prints what is wrong if any required limit is missing,
zero, null, a placeholder, or unsafe (live mode, options, margin, short
selling enabled without the user's recorded authorization). Claude must not
run `/trader-budget`, `/trader-risk` or `/trader-broker` while preflight
fails.

## Limits (all values come from `trader/config.json`)

| limit | config key | enforced by | notes |
| --- | --- | --- | --- |
| Account budget | `budget` | `/trader-budget`, `/trader-risk` | Money the user can afford to lose. User must set. |
| Max risk per trade | `max_loss_per_trade_usd` | `/trader-budget` (sizing), `/trader-risk` (block) | Loss if the stop fills at its price. User must set. |
| Max daily loss | `max_daily_loss_usd` | `/trader-risk` | Counts the full planned max loss of every entry placed today, win or lose. |
| Max trades per day | `max_trades_per_day` | `/trader-risk` | Entries only. |
| Max orders per day | `max_orders_per_day` | `/trader-risk` | |
| Max simultaneous positions | no config key today | Claude, by procedure | See "Gaps" below. |
| Position size cap | `max_position_pct`, `max_order_usd`, `min_order_usd` | `/trader-budget`, `/trader-risk` | |
| Cash buffer | `cash_buffer_pct` | both | |
| Reward:risk minimum | `min_reward_risk` | `/trader-exit` (note), `/trader-risk` (block) | |
| Stop required | `require_stop` | `/trader-risk` | Must stay true. |
| Entry window | `no_entries_before`, `no_entries_after` | `/trader-risk`, `/trader-entry` | New York time. |
| Flat by | `flat_by` | `/trader-exit`, `/trader-alerts` | No unplanned overnight holds. |
| Options, margin, short | `allow_options`, `allow_margin`, `allow_short` | `/trader-risk` | Must stay false unless authorized. |
| Pattern day trader guard | `pdt_guard` | `/trader-risk` | Depends on the user's broker; see KNOWLEDGE_BASE.md. |
| Blocked tickers | `blocked` | `/trader-risk` | |

Rules about relationships between values (checked by preflight):

- Max loss per trade must not exceed max daily loss.
- Max loss per trade must be a small fraction of the budget. The system does
  not pick the fraction, but preflight prints it and Claude asks the user to
  confirm it consciously. A common convention among practitioners is to risk
  a small single-digit percent or less of account equity per trade (T1/T2
  convention, not a guarantee of safety); the user decides.
- The sum of "max trades per day" x "max loss per trade" is the theoretical
  worst planned day. Claude states it, and states that real losses can be
  larger (see slippage and gaps).

## Three kinds of loss

Never mix them up in a message or in the journal.

| term | definition | where it appears |
| --- | --- | --- |
| Planned loss | (entry price minus stop price) times shares. The loss if the stop fills exactly at its price. | `/trader-budget`, `/trader-risk` "max loss" |
| Potential real execution loss | The loss if the stop fills worse: gap through the stop, a halt, thin liquidity, a fast market, slippage on a market stop order. Not capped by anything. | Claude states it qualitatively and with a stressed example. |
| Actual realized loss | What the broker's fill records show. | `memory/trading_journal.md` |

**A stop price is not a guaranteed execution price.** A stop order becomes a
market order (or a limit order, if a stop-limit is used) when the stop price
trades. In a gap or a halt it can fill far beyond the stop. A stop-limit can
fail to fill at all and leave the position open. The tools report the planned
loss; they cannot report the real one in advance. Claude states this once per
trade proposal.

Stress example to attach to a proposal: "Planned loss $X. If the stock gaps
through the stop by 2x the risk per share, the loss is about 3x $X." (This
multiplication is arithmetic, not a forecast.)

## Procedures

### Position sizing

Size comes from the stop, not from conviction:
`shares = floor(max_loss_per_trade / (entry - stop))`, then the smallest of
the position, order, and cash limits (this is what `/trader-budget` does).
Never move the stop to get more shares. A stop too far for the max loss is a
refusal, not a smaller order.

### Consecutive losses

The tools do not count consecutive losses. Procedure for Claude: read
`memory/trading_journal.md` at session start. After
`<<SET: consecutive loss pause threshold, e.g. N losses in a row>>` losses in
a row, stop proposing new entries for the session and recommend a review.
Until the user sets the threshold in USER_PROFILE.md, Claude recommends a
pause after any two consecutive full-size losses and asks the user to choose
a number. This is a recommendation only; the hard limits are the config
limits.

### Drawdown

The tools do not track drawdown. `memory/performance.md` holds the equity
curve inputs and maximum drawdown, computed from recorded trades only.
`<<SET: max drawdown that pauses trading, in dollars or percent>>` is set by
the user. Until set, Claude flags every new peak-to-trough decline to the
user and asks whether to pause.

### After a loss

Limits do not loosen. No size increase, no wider stop, no extra trade to
"get it back". If the user asks for one, cite rule 6 and decline.

### Maximum simultaneous positions and correlation

There is no config key for simultaneous positions and the tools do not model
correlation. Procedure: before proposing a second concurrent position, Claude
lists the open positions, states their sector and likely correlation (two
semiconductor longs are one bet), and counts combined planned loss. The
combined planned loss must not exceed max daily loss. If the user has not
set `<<SET: max simultaneous positions>>`, the default is one open position
at a time.

### Gap, earnings, and news risk

- Day trades are flat by `flat_by`. The main protection against gaps is
  not holding overnight.
- A scheduled earnings report inside the trade window (before the open,
  during the day, or any overnight hold) is a blocker for a standard day
  trade unless the user explicitly accepts the event risk, recorded in the
  journal. The tools do not check earnings dates automatically: use
  `/trader-news`, `/trader-analyst`, and an independent source for the date.
- A fresh high-impact headline, an offering, a halt, or a regulatory item
  found in `/trader-news` is a stop-and-reassess event before entry.
- Scheduled macro releases (see MARKET_STRUCTURE.md) are time-boxed no-trade
  zones by default: avoid new entries in the minutes around them unless the
  strategy explicitly trades them.

### Trading halts

A halted stock cannot be exited. Orders cannot execute, stops cannot fire,
and the reopening price can be far away. The system does not detect halts
from free data reliably (the news skill tags halt headlines; the scanner
treats missing bars as a possible halt). Avoid stocks with recent halts and
treat any halt as an unquantified risk.

### Slippage and liquidity

- Market orders and stop orders fill at what the market gives. Wide spreads
  and thin books increase slippage.
- Liquidity filters: the scanner's `--min-price` and `--min-volume`
  options. The daily scan defaults to 5 and 1,000,000; the ORB scan
  defaults to no volume minimum, so pass `--min-volume` explicitly there.
  Defaults are conventions, not the user's
  preferences; `<<SET: minimum price and volume>>` in USER_PROFILE.md.
- Backtests and simulations that ignore slippage and fees overstate results.
  Claude states the cost assumptions of anything it quotes. The Time
  Machine assumes a stop fills at the stop, which understates real losses.

### Exposure

Total capital at risk now = sum of planned losses of open positions. Keep it
inside max daily loss. Check the portfolio file for holdings.

## Gaps in tool enforcement (Claude must compensate by procedure)

1. Max simultaneous positions and correlation: not enforced.
2. Consecutive-loss and drawdown pauses: not enforced.
3. Earnings and macro-calendar blocks: not enforced. (News is advisory.)
4. Null or zero limits disable checks: fixed in practice only by
   `scripts/preflight.py`, a layer added here; the skills are unchanged.
5. The daily loss counter reads `trader/state/broker.json`, which records
   planned max losses of entries placed through `/trader-broker`. Trades made
   outside the pack, or actual realized losses beyond the plan, do not feed
   it. If the user trades elsewhere, tell them the counter is blind to it.
6. The Time Machine counts a gap through the stop as -1R. Real fills can be
   worse.

## What Claude says when risk is in doubt

"I cannot validate this trade because ___. Not trading is the safe default."
