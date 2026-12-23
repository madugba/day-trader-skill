---
name: ORDER_FLOW_AND_ORDER_TYPES
description: Order types, auctions, venues, market makers, US rules and costs a desk trader must know
---

# Order flow, order types and US rules

Authority level: 4 (knowledge). Mechanics here are T1 unless marked "verify".
Rules and thresholds change: check the exchange, SEC, FINRA and the broker
before relying on any number marked verify.

## Who is in the market

| participant | what they do | why it matters |
| --- | --- | --- |
| Retail | Small orders, often routed to wholesalers | Large share of volume, often reacts to news and social media |
| Institutions | Large orders sliced by algorithms (VWAP, TWAP, participation) | Create persistent volume and trends, and the closing auction |
| Market makers and wholesalers | Quote both sides, earn the spread | Provide liquidity, step back in stress |
| Designated market makers (NYSE) | Have obligations to maintain fair and orderly trading in assigned stocks, run the opening and closing auctions | Explain why NYSE opens and closes are auctions, not continuous |
| High-frequency traders | Fast quoting, arbitrage, momentum ignition | Tighten spreads in calm markets, vanish in stress |
| Hedge funds, prop desks | Event, momentum, stat-arb | Crowded trades unwind violently |

## Orders

| order | what it does | day-trading note |
| --- | --- | --- |
| Market | Fills now at the best available price | Slippage in thin names and at the open. Avoid by default. |
| Limit | Fills at the limit or better, may not fill | Default for entries. Price control, no fill guarantee. |
| Stop (stop-market) | Becomes a market order when the stop price trades | A stop is not a guaranteed fill: gaps and fast moves fill worse. |
| Stop-limit | Becomes a limit order at the stop | Can fail to fill in a fast move, leaving the position unprotected. |
| Trailing stop | Stop that follows price by an amount or percent | Mechanical, does not know about structure. |
| Bracket / OCO / OTO / OTOCO | Entry with linked stop and target, or one-cancels-other | Preferred: the stop is live the moment the entry fills. Check the broker supports it for the asset. |
| IOC / FOK | Immediate-or-cancel, fill-or-kill | Execution control for larger size. |
| Day / GTC | Expiry | Day orders for day trades. GTC stops can survive into a gap. |
| MOO / MOC / LOO / LOC | Market or limit on open or close | Feed the auctions. Cutoffs apply (verify NYSE and Nasdaq cutoffs). |
| Extended hours | Limit orders only at most brokers | Thin and wide: see MARKET_STRUCTURE.md. |

Execution quality: look at the quoted spread, size at the bid and ask, and
average volume before placing. Spread is a cost paid twice (in and out).

## Quotes, venues and rules

- **NBBO and Reg NMS (T1).** US equity quotes are consolidated into a
  national best bid and offer, and trading centres may not trade through a
  better displayed price. Retail orders usually route per broker policy,
  often to wholesalers who may improve the price.
- **Level 1 versus Level 2.** Level 1 is best bid and offer and last trade.
  Level 2 shows depth. Depth can be spoofed or pulled, so it is a clue, not
  proof.
- **Tape.** Time and sales shows prints. Prints at the ask versus the bid
  hint at aggression, but block prints and dark pool prints are ambiguous.
- **Auctions (T1).** The opening cross sets the official open, the closing
  cross the official close. Imbalance data is published ahead of the close.
- **Limit up limit down (LULD).** Price bands pause trading in a stock that
  moves too far too fast (verify the current band percentages and tiers).
- **Market-wide circuit breakers.** Declines in the S&P 500 of 7%, 13% and 20%
  from the prior close trigger halts (verify). Level 3 ends the day.
- **Short sale restriction (Rule 201, verify).** A stock that falls 10% from
  the prior close can only be shorted on an uptick for the rest of that day
  and the next. Shorting needs shares to borrow: hard-to-borrow names have
  high fees and can squeeze.
- **Settlement.** US stocks settle one business day after the trade (T+1,
  since May 2024, verify). Good faith and cash account rules limit reusing
  unsettled cash: a cash account trader can be restricted for violations.
- **Pattern day trader rule (verify, FINRA has been changing it).** The
  long-standing rule: four or more day trades in five business days in a
  margin account makes the account a pattern day trader, which requires
  25,000 USD minimum equity. Check the current rule and the broker's policy
  before trading. `pdt_guard` in the config template exists for this.
- **Wash sale rule (tax, verify).** Not tax advice: losses may be disallowed
  when the same security is bought within 30 days. Ask a tax professional.
- **Fees and costs.** Commissions, per-share or regulatory fees on sales,
  spread, slippage, financing on margin and borrow. Include them in
  expected value: they are the largest reason small edges vanish.

## Reading flow (T3: heuristics, not proof)

- Volume confirms interest, it does not give direction.
- Relative volume (today versus normal for the time of day) is more useful
  than raw volume.
- A breakout on thin volume or into a wide spread is suspect.
- VWAP is where the average share traded today. Institutions benchmark to it.
  Price above it means buyers are in control for the day on average, below the
  opposite. It resets each day and is not computed by this repo yet.
- Failed moves (break a level, quickly reclaim it) tell more than successful
  ones: they show who is trapped.
- Halt resumptions, auction imbalances and large prints at the close are
  real information. Unconfirmed social media rumours are not.

## What the repo tools cover

The skills compute entries, exits, sizing, risk and the broker bridge. They do
not provide Level 2, tape reading or live auction data. Say so when a
question needs them.
