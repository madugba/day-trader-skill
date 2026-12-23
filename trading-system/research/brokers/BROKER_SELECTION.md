---
name: BROKER_SELECTION
description: MT5 broker comparison for a Germany resident and a Nigeria resident: rules, protection, funding, shortlist, checks
---

# Broker selection: Germany resident versus Nigeria resident

Date: 2026-12-23. Status: open. Authority level 5 (research).
Question: which MT5 brokers (demo first, EUR 500) suit the user, for the two
cases he named: opening as a Germany resident, or as a Nigeria resident?
Sources: the regulators' and brokers' own pages where reachable, plus news and
comparison sites read as stored copies from 22 to 23 December 2026. Nothing
was signed up for or opened. Comparison sites earn money from brokers: they
are lists of leads, not tests. Every row marked UNVERIFIED must be checked on
the broker's own legal pages and the regulator's register before any money
moves. This is not legal, tax or investment advice.

## Rules that do not change by case

1. **Open the account truthfully, under the holder's real country of
   residence, real name and real documents.** The country of residence picks
   the broker entity and the protections. Choosing another country to reach
   higher leverage or a different entity is a breach of the broker's terms
   and anti-money-laundering rules. It can get the account closed and funds
   frozen, and the protections may not apply. If the user lives in Germany, he
   opens as a Germany resident, even if he is a Nigerian citizen with Nigerian
   bank accounts. If he lives in Nigeria, he opens as a Nigeria resident.
2. **Risk limits do not depend on the leverage a broker offers.** Offshore
   entities often offer 1:500 or more. The plan stays within 30:1 (set the
   account leverage to 30 or lower if the broker allows it), risk per trade
   0.5%, daily loss 3R, margin at most 20% of the balance
   (OPERATING_PARAMETERS.md, `scripts/fxsize.py`). High available leverage
   does not raise any limit.
3. Demo accounts first, on the same legal entity and server as the account
   that would go live, because spreads, execution and rules differ by entity.
4. No bonuses, credits, signal sellers, managed accounts or "guaranteed" return
   offers. Claude does not open accounts, sign up, fund or log in.

5. **Citizenship is not residence.** Brokers place clients by the country of
   residence on the proof of address, not by passport or by the nationality of
   a bank account. A citizen of one country who lives in another is onboarded
   under the country of residence. A preference for an offshore entity to avoid
   EU rules is not open to an EU resident, and using another country's address
   or identity would breach the broker's terms and risks a closed account and
   frozen funds. This research does not look for ways around residency checks.
   The EU rules cost the plan almost nothing: the 30:1 cap is looser than what
   the 0.5% risk rule already limits.

## Case A: Germany resident (the case that applies to the profile's country)

| item | what applies | status |
| --- | --- | --- |
| Regulator | A BaFin-licensed firm, or an EU or EEA firm passported into Germany (for example under CySEC) | The user checks the entity in BaFin's company database and the ESMA register |
| Leverage | ESMA retail caps: 30:1 on major pairs, 20:1 non-major pairs and gold, down to 2:1 on crypto | ESMA product intervention measures, verified from ESMA's page |
| Protections | Margin close-out at 50% of required margin, negative balance protection per account, no trading incentives, standard risk warning with the percentage of losing accounts | Same ESMA page. Verified |
| Client funds | Segregated by EU rules, with an investor compensation scheme, whose limit and coverage differ by country and entity | UNVERIFIED per broker: read the client agreement |
| Funding | SEPA transfer from a bank account in the user's own name, cards, some e-wallets. Withdrawals back to the same source | Typical, UNVERIFIED per broker |
| Nigerian bank accounts | A broker usually requires deposits from accounts in the holder's name and may query payments from another country. Ask the broker's compliance team before depositing from a Nigerian account | UNVERIFIED |
| Local tax | Rules for CFD and forex gains and losses are specific: ask a Steuerberater | Not advice |
| Cost | Typically standard or raw account, commission clearly stated | Check EUR/USD spread in your hours |

Shortlist to check first (all listed on a comparison page as offering MT5;
none has been checked here for German eligibility, entity or demo terms):

| rank | broker | why | also gives | what to verify |
| --- | --- | --- | --- | --- |
| 1 | Pepperstone | Listed for MT5 and cTrader, well known for tight EUR/USD pricing | cTrader official MCP as a fallback | EU entity serves Germany, demo, EUR account, commission |
| 2 | IC Markets | Listed for MT5 and cTrader | cTrader official MCP | EU entity serves Germany, demo, EUR account |
| 3 | Tickmill | Listed for MT5, EU entity exists | | Same, plus 0.01 lot minimum |
| 4 | FP Markets | Listed for MT5 and cTrader | cTrader official MCP | EU entity serves Germany |
| 5 | Admiral Markets | Listed for MT5, EU base | | German clients, demo |
| 6 | OANDA | Listed for MT5, free practice accounts, streaming API useful as a price cross-check | Practice API for the freshness check | Whether its EU entity accepts Germany residents and offers MT5 demo to them. Its own eligibility page decides |

## Case B: Nigeria resident (only after a real move there; for reference)

### Local law, as far as verified

| item | finding | status |
| --- | --- | --- |
| Is it legal for an individual to trade forex? | Reported legal, never criminalised, and the Investments and Securities Act 2025 (signed March 2025) targets operators and promoters, not traders | From a comparison and news site, not the Act itself: UNVERIFIED |
| SEC Nigeria | The Act puts online forex platforms under the SEC: running an unregistered platform for Nigerians is an offence (fine and prison). Draft Rules on Online Forex Trading and CFDs were published 1 September 2026 and are only proposed | Reported by Nairametrics and shown on the SEC site: draft, not in force |
| Offshore brokers under the draft | The draft would reach foreign brokers that list Nigeria as a supported country, let Nigerians open accounts, market through local affiliates, or have Nigerian support. It also proposes segregated funds at CBN-licensed banks, leverage caps (numbers not seen), a ban on bonuses and binary options, and a naira pairs ban without SEC approval | Draft. Transition of 3 months to apply and 6 to comply after any final rules (reported) |
| Can a retail forex broker register today? | One site reports that as of August 2026 no retail forex licensing framework existed yet | UNVERIFIED |
| Consequence | A broker taking Nigerian clients today has no Nigerian regulator. If rules go final, such brokers may leave Nigeria or restrict clients with little notice. Disputes go to the broker's own offshore regulator | Risk to plan for |
| CBN | A December 2025 circular requires multi-factor authentication for foreign card spending above 200 USD a day, 500 a week or 1,000 a month. Nothing read says it bars funding a broker, and CBN rules on buying foreign currency and moving money abroad were not read in detail | Partly verified: ask your bank |
| Tax | Nigerian tax on trading income was not researched: ask a Nigerian tax adviser | Not covered |

### Brokers and protection

| item | what applies |
| --- | --- |
| Entity serving Nigerians | Usually an offshore entity (for example under a regulator in South Africa, Mauritius, Seychelles, St Vincent or similar), not the EU or UK entity. Read the client agreement to see which company and regulator hold your account |
| Leverage | Often far above 30:1. The ESMA limits and the negative balance and close-out rules need not apply. Ask in writing whether negative balance protection applies to your entity |
| Compensation scheme | Often none or limited. UNVERIFIED per broker |
| Brokers listed as available to Nigerians on one comparison page (not tested, regulators as listed there) | Moneta Markets, VT Markets, PU Prime, TradingPRO, LHFX. That page also says none is regulated locally. None checked here |
| OANDA | Nigeria is not on OANDA's list of countries it accepts partner traffic from (its EU site page read), so a Nigeria resident probably cannot open an OANDA account. Its own eligibility page decides. The practice account and API may still be offered separately: UNVERIFIED |
| Funding and withdrawal routes | Bank wire in dollars, cards (naira cards are often declined for offshore merchants), local payment agents, peer-to-peer and crypto. All UNVERIFIED here and mixed in risk. P2P and agents bring fraud and anti-money-laundering exposure. A bank wire from an account in the user's name is the cleanest. Test a small deposit and a small withdrawal first |
| Risks | Broker exit if rules change, withdrawal delays, spread widening, funds held offshore, no local recourse |

Shortlist for the Nigeria case: no broker can be recommended with the checking
done so far. Choose among brokers whose Nigerian-serving entity is regulated by
a real supervisor, has segregated client funds, a long track record, published
withdrawal terms and negative balance protection in writing. Candidates to
check, with their Nigerian-serving entity, regulator and terms: the brokers
above that list Nigeria, and whether Pepperstone, IC Markets, FP Markets and
Tickmill accept Nigeria residents through their international entities. Check
OANDA's eligibility page. Prefer the one that also offers cTrader, so the
official cTrader MCP is a fallback.

See `BROKER_CONNECTABILITY.md` for which of these brokers Claude can connect to
and what it could do through each bridge.

## Recommendation

1. **Use the case that matches where he actually lives.** The profile says
   Germany, so Case A applies and Case B is only for after a real move: EU leverage caps, negative balance
   protection, segregated funds, and a regulator in the EU. Fund from a
   bank account in his own name (SEPA). If he wants to use Nigerian bank
   accounts, ask the broker's compliance team first and expect questions about
   source of funds.
2. **If he lives in Nigeria**, accept that the protections are weaker, keep to
   30:1 anyway, deposit only what he can lose (the 500 EUR plan), test a
   withdrawal early, and watch the SEC final rules.
3. **Demo first in either case.** The demo costs nothing and proves the MT5 MCP
   connection and the broker's spreads. A demo may be available without full
   verification, and a live account needs identity checks and proof of address
   (UNVERIFIED per broker).
4. **Shortlist to open demos on first (Germany resident):** Pepperstone,
   IC Markets, Tickmill, FP Markets, Admiral Markets. Add OANDA if its
   eligibility page accepts Germany residents, mainly for the practice price
   feed. Rank by EUR/USD cost in the plan's hours, MT5 demo on the same entity
   as live, and the entity being BaFin-licensed or EU-passported.

## Checklist before opening any account (the user does this, Claude can help read)

1. Find the exact legal entity and regulator that will hold the account for
   his country of residence. Look it up on the regulator's own register.
2. Read the client agreement for leverage, negative balance protection,
   compensation scheme, fees, inactivity fee and withdrawal terms.
3. Confirm MT5 with a EUR account, a 0.01 lot minimum, a lot step of 0.01,
   and the EUR/USD spread and commission in the hours of OPERATING_PARAMETERS.md.
4. Confirm the terminal can be updated to MT5 build 6060 or later and the AI
   trading setting is available. Set it to require manual confirmation.
5. Funding source in his own name. Test with a small amount.
6. Never share a password in chat. Credentials stay in his own environment.

## Open item

The user said he will supply the account later. When he does, record only the
broker name and entity (no account numbers or passwords) in
`context/USER_PROFILE.md` and log it in `memory/decision_history.md`.
