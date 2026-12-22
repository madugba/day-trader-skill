#!/usr/bin/env python3
"""Preflight for the trading brain: is the personal configuration complete and safe?

Why this exists: the trader-* skills treat a missing, null or 0 limit as
"no limit", and fall back to the pack author's defaults for missing keys.
This script refuses to call a config ready until every limit is explicitly
set by the user to a usable value, and until unsafe switches are off (or are
authorized in context/USER_PROFILE.md).

It reads files only. It never changes the config, never contacts a broker,
never places an order, never prints credentials.

    python3 scripts/preflight.py                      # trader/config.json + context/USER_PROFILE.md
    python3 scripts/preflight.py --config PATH --profile PATH --json

Exit code 0: ready (warnings may be printed). 1: not ready. 2: usage error.
Standard library only, Python 3.8 or newer.
"""

import argparse
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PLACEHOLDER = re.compile(r"<<\s*SET", re.I)
HHMM = re.compile(r"^([01]?\d|2[0-3]):([0-5]\d)$")

# key -> (kind, rule text). Every key must be PRESENT in the file (no silent defaults).
POSITIVE_NUMBERS = ["budget", "max_loss_per_trade_usd", "max_daily_loss_usd", "max_order_usd",
                    "min_reward_risk"]
POSITIVE_INTS = ["max_trades_per_day", "max_orders_per_day"]
NONNEG_NUMBERS = ["min_order_usd", "cash_buffer_pct"]
BOOLS = ["require_stop", "paper", "allow_options", "allow_margin", "allow_short", "pdt_guard",
         "fractional"]
TIMES = ["no_entries_before", "no_entries_after", "flat_by"]
REQUIRED_OTHER = ["max_position_pct", "broker", "blocked"]

# profile switches that authorize leaving the safe default
AUTH = {
    "paper": ("LIVE_TRADING_AUTHORIZED", False, "live trading (paper is false)"),
    "allow_options": ("OPTIONS_AUTHORIZED", True, "options"),
    "allow_margin": ("MARGIN_AUTHORIZED", True, "margin or leverage"),
    "allow_short": ("SHORT_SELLING_AUTHORIZED", True, "short selling"),
}


def read_json(path):
    with open(path, encoding="utf-8") as fh:
        return json.load(fh)


def is_number(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def minutes(hhmm):
    h, m = hhmm.split(":")
    return int(h) * 60 + int(m)


def profile_flags(path):
    """Read 'KEY: value' lines from the profile. Returns (status, {KEY: 'yes'|'no'|other})."""
    flags = {}
    status = None
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            m = re.match(r"^\s*([A-Z_]{4,}):\s*(.*?)\s*$", line)
            if not m:
                continue
            k, v = m.group(1), m.group(2).strip().lower()
            if k == "STATUS":
                status = v
            else:
                flags[k] = v
    return status, flags


def check(cfg, status, flags):
    errors, warnings, info = [], [], []

    if not isinstance(cfg, dict):
        return ["trader/config.json is not a JSON object"], warnings, info

    # 1. every required key present, no placeholders left
    required = (POSITIVE_NUMBERS + POSITIVE_INTS + NONNEG_NUMBERS + BOOLS + TIMES + REQUIRED_OTHER)
    for k in required:
        if k not in cfg:
            errors.append("%s is missing (the skills would silently use the pack author's default)" % k)
    for k, v in cfg.items():
        if k.startswith("_"):
            continue  # documentation keys such as _README
        if isinstance(v, str) and PLACEHOLDER.search(v):
            errors.append("%s still holds a placeholder: %s" % (k, v))

    def present(k):
        return k in cfg and not (isinstance(cfg[k], str) and PLACEHOLDER.search(cfg[k]))

    # 2. limits usable (a null or 0 limit disables the check in the skills)
    for k in POSITIVE_NUMBERS:
        if present(k) and not (is_number(cfg[k]) and cfg[k] > 0):
            errors.append("%s must be a number greater than 0 (null or 0 disables the check in the skills); got %r" % (k, cfg[k]))
    for k in POSITIVE_INTS:
        if present(k) and not (isinstance(cfg[k], int) and not isinstance(cfg[k], bool) and cfg[k] >= 1):
            errors.append("%s must be a whole number of at least 1; got %r" % (k, cfg[k]))
    for k in NONNEG_NUMBERS:
        if present(k) and not (is_number(cfg[k]) and cfg[k] >= 0):
            errors.append("%s must be a number of 0 or more; got %r" % (k, cfg[k]))
    if present("cash_buffer_pct") and is_number(cfg["cash_buffer_pct"]) and cfg["cash_buffer_pct"] >= 100:
        errors.append("cash_buffer_pct must be under 100")
    if present("max_position_pct") and not (is_number(cfg["max_position_pct"]) and 0 < cfg["max_position_pct"] <= 100):
        errors.append("max_position_pct must be a number above 0 and at most 100; got %r" % (cfg["max_position_pct"],))
    for k in BOOLS:
        if present(k) and not isinstance(cfg[k], bool):
            errors.append("%s must be true or false; got %r" % (k, cfg[k]))
    for k in TIMES:
        if present(k) and not (isinstance(cfg[k], str) and HHMM.match(cfg[k])):
            errors.append("%s must be a New York time like \"15:30\" (null switches the check off in the skills); got %r" % (k, cfg[k]))
    if present("blocked") and not isinstance(cfg["blocked"], list):
        errors.append("blocked must be a list (it may be empty)")

    # 3. safety switches
    if cfg.get("require_stop") is not True and present("require_stop"):
        errors.append("require_stop must stay true: no trade without a stop")
    if status != "configured":
        errors.append("context/USER_PROFILE.md STATUS is %r, not 'configured': the user has not confirmed their profile" % (status,))
    for key, (flag, unsafe_value, words) in AUTH.items():
        if key not in cfg or not isinstance(cfg[key], bool):
            continue
        if cfg[key] is unsafe_value:
            if flags.get(flag) != "yes":
                errors.append("config enables %s but USER_PROFILE.md %s is not 'yes' (explicit user authorization is required)" % (words, flag))
            else:
                warnings.append("%s is on, authorized in USER_PROFILE.md" % words)

    # 4. relationships and sanity
    try:
        if all(present(k) and is_number(cfg[k]) for k in ("max_loss_per_trade_usd", "max_daily_loss_usd")):
            if cfg["max_loss_per_trade_usd"] > cfg["max_daily_loss_usd"]:
                errors.append("max_loss_per_trade_usd is larger than max_daily_loss_usd")
        if all(present(k) and is_number(cfg[k]) for k in ("max_loss_per_trade_usd", "budget")):
            if cfg["budget"] > 0:
                if cfg["max_loss_per_trade_usd"] > cfg["budget"]:
                    errors.append("max_loss_per_trade_usd is larger than the budget")
                else:
                    info.append("planned max loss per trade is %.2f%% of the budget" % (100.0 * cfg["max_loss_per_trade_usd"] / cfg["budget"]))
        if all(present(k) and is_number(cfg[k]) for k in ("max_loss_per_trade_usd", "max_daily_loss_usd", "budget")) and cfg["budget"] > 0:
            info.append("daily loss limit is %.2f%% of the budget" % (100.0 * cfg["max_daily_loss_usd"] / cfg["budget"]))
        if present("max_trades_per_day") and present("max_loss_per_trade_usd") and \
                isinstance(cfg["max_trades_per_day"], int) and is_number(cfg["max_loss_per_trade_usd"]):
            worst = cfg["max_trades_per_day"] * cfg["max_loss_per_trade_usd"]
            info.append("worst planned day if every trade is full size and stops out: %.2f (real losses can be larger: gaps, slippage, halts)" % worst)
            if is_number(cfg.get("max_daily_loss_usd")) and worst > cfg["max_daily_loss_usd"] > 0:
                info.append("max_trades_per_day x max loss per trade exceeds the daily loss limit: the daily limit will stop trading first")
        times = [cfg.get(k) for k in TIMES]
        if all(isinstance(t, str) and HHMM.match(t) for t in times):
            a, b, c = (minutes(t) for t in times)
            if not (a < b <= c):
                errors.append("times must satisfy no_entries_before < no_entries_after <= flat_by")
    except (TypeError, ValueError, KeyError):
        pass  # already reported above

    ua = cfg.get("sec_user_agent")
    if not isinstance(ua, str) or not ua.strip() or "example.com" in ua or PLACEHOLDER.search(ua):
        warnings.append("sec_user_agent is not set: /trader-news filings and /trader-analyst will be skipped or refuse to run")
    if cfg.get("paper") is True:
        info.append("mode: PAPER")
    return errors, warnings, info


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--config", default="trader/config.json")
    ap.add_argument("--profile", default=os.path.join(ROOT, "context", "USER_PROFILE.md"))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)

    errors, warnings, info = [], [], []
    cfg, cfg_ok = None, False
    if not os.path.exists(a.config):
        errors.append("%s does not exist: copy config/trader.config.template.json to it and fill it in with the user" % a.config)
    else:
        try:
            cfg = read_json(a.config)
            cfg_ok = True
        except (OSError, ValueError) as e:
            errors.append("%s could not be read: %s" % (a.config, e))
    status, flags = None, {}
    if not os.path.exists(a.profile):
        errors.append("%s does not exist" % a.profile)
    else:
        status, flags = profile_flags(a.profile)
    if cfg_ok:
        e, w, i = check(cfg, status, flags)
        errors += e
        warnings += w
        info += i

    ready = not errors
    if a.json:
        print(json.dumps({"ready": ready, "errors": errors, "warnings": warnings, "info": info}, indent=2))
    else:
        print("PREFLIGHT %s" % ("PASSED" if ready else "FAILED"))
        for e in errors:
            print("  ERROR   %s" % e)
        for w in warnings:
            print("  WARNING %s" % w)
        for i in info:
            print("  info    %s" % i)
        if not ready:
            print("Do not run /trader-budget, /trader-risk or /trader-broker until this passes.")
        print("Education and tooling, not financial advice. This check does not make a trade safe.")
    return 0 if ready else 1


if __name__ == "__main__":
    sys.exit(main())
