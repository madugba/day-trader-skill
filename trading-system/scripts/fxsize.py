#!/usr/bin/env python3
"""Forex position size from the stop: lots, real risk, margin and a refusal when the minimum lot is too big.

The stock skills size whole shares in USD. Forex needs lots, pip value in the
account currency, and the broker's minimum lot. This script does that sum
from numbers YOU supply (including the conversion rates). It never fetches a
price or contacts a broker, and it never places an order.

    python3 scripts/fxsize.py --pair EURUSD --direction long --balance 500 \
        --risk-pct 0.5 --entry 1.1000 --stop 1.0975 --quote-to-account 0.909 \
        --base-to-account 1 --leverage 30 --spread-pips 0.8 --target 1.1050

--quote-to-account: how many units of the account currency one unit of the
pair's QUOTE currency is worth (for EURUSD in a EUR account, 1 / EURUSD).
--base-to-account: the same for the BASE currency (EURUSD in a EUR account: 1).
Take both from a live quote and say its source and time.

Prints OK or REFUSE with the reason. Sizing rounds the lots DOWN to the lot
step. If even the minimum lot risks more than allowed, it REFUSES: it never
quietly takes a bigger risk. Exit code 0 for OK, 1 for REFUSE, 2 for bad input.
Standard library only.
"""

import argparse
import json
import math
import sys


def positive(name, v):
    if not (isinstance(v, (int, float)) and math.isfinite(v) and v > 0):
        raise ValueError("%s must be a finite number greater than 0" % name)
    return float(v)


def size(pair, direction, balance, entry, stop, quote_to_account, base_to_account,
         risk_pct=None, risk_amount=None, target=None, leverage=30.0, spread_pips=0.0,
         min_lot=0.01, lot_step=0.01, contract_size=100000.0, pip_size=None,
         max_margin_pct=20.0):
    pair = pair.upper().replace("/", "")
    if direction not in ("long", "short"):
        raise ValueError("direction must be long or short")
    balance = positive("balance", balance)
    entry, stop = positive("entry", entry), positive("stop", stop)
    q2a, b2a = positive("quote-to-account", quote_to_account), positive("base-to-account", base_to_account)
    leverage, min_lot = positive("leverage", leverage), positive("min-lot", min_lot)
    lot_step, contract = positive("lot-step", lot_step), positive("contract-size", contract_size)
    if (risk_pct is None) == (risk_amount is None):
        raise ValueError("give exactly one of --risk-pct or --risk-amount")
    allowed = balance * positive("risk-pct", risk_pct) / 100.0 if risk_pct is not None \
        else positive("risk-amount", risk_amount)
    if spread_pips < 0 or not math.isfinite(spread_pips):
        raise ValueError("spread-pips must be 0 or more")
    if (direction == "long" and stop >= entry) or (direction == "short" and stop <= entry):
        raise ValueError("the stop must be below the entry for a long and above it for a short")
    if target is not None:
        target = positive("target", target)
        if (direction == "long" and target <= entry) or (direction == "short" and target >= entry):
            raise ValueError("the target must be beyond the entry in the trade direction")
    if pip_size is None:
        pip_size = 0.01 if pair.endswith("JPY") else 0.0001
    pip_size = positive("pip-size", pip_size)

    stop_pips = abs(entry - stop) / pip_size
    risk_per_lot = stop_pips * pip_size * contract * q2a  # loss at the stop for 1.0 lot
    raw = allowed / risk_per_lot
    lots = math.floor(round(raw / lot_step, 9)) * lot_step
    lots = round(lots, 8)
    out = {"pair": pair, "direction": direction, "stop_pips": round(stop_pips, 2),
           "allowed_risk": round(allowed, 2), "risk_per_lot": round(risk_per_lot, 2),
           "min_lot": min_lot, "verdict": "OK", "reason": ""}
    if lots < min_lot:
        min_risk = min_lot * risk_per_lot
        out.update(verdict="REFUSE", lots=0.0,
                   reason="the minimum lot %g would risk %.2f at this stop, above the allowed %.2f. "
                          "Use a tighter stop only if the chart structure supports it, or skip the trade. "
                          "The widest stop that fits is about %.1f pips."
                          % (min_lot, min_risk, allowed, allowed / (min_lot * pip_size * contract * q2a)))
        return out
    real = lots * risk_per_lot
    margin = lots * contract * b2a / leverage
    spread_cost = spread_pips * pip_size * contract * q2a * lots
    out.update(lots=lots, real_risk=round(real, 2), real_risk_pct=round(100 * real / balance, 3),
               spread_cost=round(spread_cost, 2), risk_incl_spread=round(real + spread_cost, 2),
               margin_required=round(margin, 2), margin_pct_of_balance=round(100 * margin / balance, 1))
    if target is not None:
        reward = abs(target - entry) / pip_size * pip_size * contract * q2a * lots
        out["planned_reward"] = round(reward, 2)
        out["reward_to_risk"] = round(reward / real, 2)
        out["reward_to_risk_after_spread"] = round((reward - spread_cost) / (real + spread_cost), 2)
    if margin > balance * max_margin_pct / 100.0:
        out.update(verdict="REFUSE", reason="margin %.2f is more than %.0f%% of the balance" % (margin, max_margin_pct))
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pair", required=True)
    ap.add_argument("--direction", required=True, choices=("long", "short"))
    ap.add_argument("--balance", type=float, required=True, help="account balance in account currency")
    ap.add_argument("--risk-pct", type=float)
    ap.add_argument("--risk-amount", type=float, help="risk in account currency")
    ap.add_argument("--entry", type=float, required=True)
    ap.add_argument("--stop", type=float, required=True)
    ap.add_argument("--target", type=float)
    ap.add_argument("--quote-to-account", type=float, required=True)
    ap.add_argument("--base-to-account", type=float, required=True)
    ap.add_argument("--leverage", type=float, default=30.0)
    ap.add_argument("--spread-pips", type=float, default=0.0)
    ap.add_argument("--min-lot", type=float, default=0.01)
    ap.add_argument("--lot-step", type=float, default=0.01)
    ap.add_argument("--contract-size", type=float, default=100000.0)
    ap.add_argument("--pip-size", type=float)
    ap.add_argument("--max-margin-pct", type=float, default=20.0)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        res = size(a.pair, a.direction, a.balance, a.entry, a.stop, a.quote_to_account,
                   a.base_to_account, a.risk_pct, a.risk_amount, a.target, a.leverage,
                   a.spread_pips, a.min_lot, a.lot_step, a.contract_size, a.pip_size,
                   a.max_margin_pct)
    except ValueError as e:
        print("fxsize.py: %s" % e, file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(res, indent=2))
    else:
        print("%s: %s" % (res["verdict"], res["reason"] or "lots %g" % res["lots"]))
        for k, v in res.items():
            if k not in ("verdict", "reason"):
                print("  %-28s %s" % (k, v))
    return 0 if res["verdict"] == "OK" else 1


if __name__ == "__main__":
    sys.exit(main())
