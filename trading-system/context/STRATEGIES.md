---
name: STRATEGIES
description: Strategy definitions, evidence status, and which skill supports each
---

# Strategies

Authority level: 4 (validated strategy definitions) for anything marked
Validated, level 5 (experimental) for everything else. Right now **no
strategy is validated for this user**: there are zero recorded trades in
`memory/` and no experiment has met the evidence threshold. Every strategy
below is therefore **UNVALIDATED** and is used for paper trading and
simulation only.

No performance statistics appear in this file. Do not add any unless they come
from `memory/performance.md` or a recorded experiment, with the sample size.

## Status labels

| label | meaning |
| --- | --- |
| UNVALIDATED | Defined and testable, no adequate recorded evidence for this user. Paper only. |
| EVIDENCE-SUPPORTED | Meets the threshold in `memory/strategy_experiments.md`. Still no guarantee. |
| ESTABLISHED | Sustained positive expectancy in the user's own recorded trades over the required sample, after costs. |
| NOT SUPPORTED | The repository has no tool for it. Do not improvise one. |

## What the repository actually implements

Verified by reading the code, not the names:

- `/trader-scanner daily` tags five daily-close rules: `breakout_20d`,
  `bull_flag`, `reclaim_ma20`, `oversold`, `oversold_bounce`. They are
  computed from daily closes only (no highs or lows).
- `/trader-scanner orb` finds 5-minute closes above the 15-minute opening
  range high.
- `/trader-entry` only times two setups: `orb` and `level` (a price the user
  gives). Long side only. It has no entry rule for flags or bounces; for
  those the user must name the level to beat.
- `/trader-exit` plans long trades only.
- `/trader-timemachine` replays the Monte Carlo for any plan, but the
  historical re-run ("the same rule on every past session") exists only for
  the `orb` setup. For a `level` setup there is no history line.

## Strategy cards

Common to all cards: long side only unless the user explicitly enables short
selling in their own config (and even then no skill plans shorts today);
minimum reward:risk and all risk limits come from `trader/config.json` and
RISK_MANAGEMENT.md; the entry must pass every stage in TRADE_VALIDATION.md.

### 1. Opening Range Breakout (ORB), long

- **Status:** UNVALIDATED for this user.
- **Skills:** `/trader-scanner orb`, `/trader-entry --setup orb`,
  `/trader-exit --stop or-mid|or-low`, `/trader-timemachine` (history
  available).
- **Works best when:** the stock has a real catalyst and elevated relative
  volume (a "stock in play"), the market is trending or at least not
  reversing, the opening range is neither tiny nor extreme relative to ATR,
  the spread is tight.
- **Tends to fail when:** the market is range-bound or choppy, the stock is
  low volume with no catalyst, the range is very wide (stop is far, size is
  small, payoff poor), a scheduled macro release lands inside the trade, the
  breakout comes late in the morning after most of the move has happened.
- **Entry criteria (as implemented):** first completed 5-minute bar after the
  15-minute range that CLOSES above the range high. A wick above, or a close
  exactly at the high, does not count.
- **Confirmation signals (optional, user-chosen):** trigger bar volume at a
  multiple of the range bars' average (`--min-volume-x`); price above VWAP;
  index and sector not falling.
- **Volume requirement:** none enforced by default. Recommended: confirm with
  `--min-volume-x` and judge relative volume at that time of day. The 9:30 bar
  holds the opening auction, so average volume of the range bars is
  inflated.
- **Stop-loss logic:** opening-range midpoint (default) or range low. A stop
  tighter than normal bar noise (a few percent of ATR) is likely to be hit
  by noise. `/trader-exit` refuses a risk under 0.05 % of the price.
- **Profit target:** 1R or 2R by default (`--target`), or a price. The target
  is a plan, not a forecast. Flat by `flat_by` regardless.
- **Invalidation:** a close back inside the range, below the stop, a new
  adverse catalyst, or a trigger that is stale by more than a bar (a late
  entry is a different trade).
- **Reward:risk requirement:** at least `min_reward_risk` from config. At 1R
  the target must come first in more than 50 % of resolved trades just to
  break even before costs; at 2R, more than 33 %.
- **Common false signals:** a breakout bar that closes barely above the
  level and reverses; breakouts into a pre-announced event; breakouts on
  thin volume; breakouts that happen when the whole market spikes on a macro
  print and then fades.
- **Historical performance requirement:** see evidence threshold below. The
  repo's own demo (TSLA, one day) is an illustration, not evidence. In that
  demo the history line was roughly a coin flip; it should not be cited as
  support.
- **Literature note:** a published study (S4 in KNOWLEDGE_BASE.md) reported
  profitable ORB results on "stocks in play" over a sample period. Treat it
  as a hypothesis source (T2), subject to the author's sample, costs
  assumptions and the fact that results published after discovery often
  weaken.

### 2. Breakout above a level (20-day closing high), long

- **Status:** UNVALIDATED.
- **Skills:** `/trader-scanner daily` tag `breakout_20d`, then
  `/trader-entry --setup level --level X`, `/trader-exit --stop price:X`.
- **Works best when:** the breakout is on above-average volume, from a base
  of several days, in a rising market, with a clear catalyst or sector
  strength.
- **Tends to fail when:** the market is range-bound, the level is only a
  closing high (scanner uses closes, not intraday highs, so it fires more
  often than an intraday-high rule), or the stock is extended already.
- **Entry criteria:** first completed bar CLOSING above the named level,
  inside the entry window.
- **Confirmation signals:** relative volume, price above VWAP, index
  supportive, no earnings inside the holding window.
- **Volume requirement:** user-chosen `--min-volume-x`; prefer relative
  volume well above normal.
- **Stop-loss logic:** the user must name it (level setups have no opening
  range). Typical constructions: back below the level, below the breakout
  bar low, or `atr:K`. The stop must fit inside max loss with a real size.
- **Target:** 1R to 2R or the next resistance, whichever is nearer. Flat by
  close for a day trade.
- **Invalidation:** closes back below the level.
- **R:R requirement:** from config, and recomputed after any price run-up
  (`/trader-risk` measures risk from the higher of plan entry and a fresh
  price).
- **False signals:** gap-ups that are already extended; closes marginally
  above the level; news-driven spikes.
- **Historical performance requirement:** as below. The Time Machine gives
  Monte Carlo odds only (no history line for level setups).

### 3. Bull flag (long)

- **Status:** UNVALIDATED.
- **Scanner definition:** up more than 10 % over the 10 sessions before the
  last 5, then the last 5 closes inside a 5 % range (daily closes).
- **Skills:** scanner tag `bull_flag` identifies candidates only. Entry
  timing is `/trader-entry --setup level` using the flag's upper boundary
  the user identifies on the chart.
- **Works best when:** a strong prior move on volume, a shallow orderly
  pullback on declining volume, a trending market.
- **Tends to fail when:** the pullback is deep or on rising volume, the
  market turns, the "flag" is a topping range.
- **Entry criteria:** a close above the flag's upper boundary.
- **Confirmation:** volume expansion on the break, price above VWAP.
- **Stop:** below the flag low or an ATR multiple; user-named.
- **Target:** measured move is a common convention (flagpole height). That is
  a convention, not evidence; use 1R to 2R as the tool does.
- **Invalidation:** close below the flag low.
- **False signals:** flags in exhausted moves; low-float spikes; sector
  rotation out.
- **Performance requirement:** as below.

### 4. Bear flag / breakdown (short)

- **Status:** NOT SUPPORTED. The repository plans long trades only and
  `allow_short` is false by default. Claude does not improvise a short plan.
  If the user wants it, say it is unsupported and list what would be
  needed: short-selling permission, borrow and locate checks, an exit
  planner for shorts, risk rules for unlimited-loss exposure, and a
  validation sample.

### 5. Oversold bounce (long)

- **Status:** UNVALIDATED, and structurally higher risk (it is counter-trend).
- **Scanner definition:** RSI(14, Wilder) under 30 yesterday and today closed
  up (`oversold_bounce`); `oversold` is RSI under 30.
- **Works best when:** the broad market is stable, the stock fell on no
  fundamental damage, volume capitulation is visible.
- **Tends to fail when:** the stock is in a news-driven downtrend (offering,
  guidance cut, fraud, regulatory), in a market sell-off, or after a gap
  down; falling knives keep falling. RSI under 30 can stay under 30.
- **Entry criteria:** user-named level (for example a close above the prior
  day high or above VWAP) via `/trader-entry --setup level`.
- **Confirmation:** reversal volume, higher low, market stabilising.
- **Stop:** below the day's low or `atr:K`; user-named.
- **Target:** VWAP or prior-day close or 1R; user-named.
- **Invalidation:** new low; a catalyst discovered in `/trader-news`.
- **R:R requirement:** from config. Gap risk is elevated; day-trade only.
- **Performance requirement:** as below.

### 6. Momentum / reclaim setups (long)

- **Status:** UNVALIDATED. There is no dedicated momentum skill.
- **Nearest tools:** scanner `reclaim_ma20` (the close before was under its
  20-day average, the last close is above it) and `breakout_20d`;
  `/trader-entry --setup level`.
- **Works best when:** relative strength vs. the index and sector, rising
  volume, a clean trend.
- **Tends to fail when:** chasing an extended move; entry far from a logical
  stop; news-only spikes.
- **Entry:** level-based, user-named. **Stop:** user-named. **Target:**
  1R to 2R.
- **Invalidation:** loses the reference level or VWAP on volume.
- **False signals:** reclaims that fail within bars; moves already priced in.

## Evidence threshold (summary; the authority is `memory/strategy_experiments.md`)

A strategy moves from UNVALIDATED to EVIDENCE-SUPPORTED only when its record
shows, after costs and slippage: a pre-registered definition, a sample of at
least 100 trades or simulated trades (not 30), an out-of-sample portion that
was not used to tune the rules, positive expectancy with a confidence
interval that does not include zero or a clear statement that it does, and
stability across at least two market regimes. ESTABLISHED additionally
requires the user's own recorded paper or live trades to agree.

The numbers 100 and the conditions above are this system's chosen standard,
not a universal law; they can be tightened, not loosened, by the user.

## Adding or changing a strategy

1. Open `memory/strategy_experiments.md` and register the hypothesis with
   its exact entry, exit, and stop definitions before looking at results.
2. Test. Record the sample, period, costs, slippage, in-sample and
   out-of-sample results, and limitations.
3. Only then edit this file, and only the status label that the evidence
   supports. Record the change in `memory/decision_history.md`.
