#!/usr/bin/env python3
"""Data freshness gate: is this quote fresh and checked enough to plan a trade on?

Run it before any plan card. It refuses (exit code 1) when the quote is
stale, from the future, taken while the market is closed, has a missing or
abnormal spread, or disagrees with a second source. It reads the numbers you
give it only: it never fetches a price, contacts a broker or places an order.
"Now" comes from the computer clock unless you pass --now (use a clock you
trust, and say so).

    python3 scripts/datacheck.py --market forex --pair EURUSD \
        --source mt5-demo --quote-time 2026-12-23T09:31:07Z \
        --bid 1.10012 --ask 1.10022 --typical-spread-pips 0.8 \
        --other-source oanda-practice --other-mid 1.10019 --tolerance-pips 1.5

Defaults: max quote age 10 seconds (live quote), abnormal spread above 3 times
typical, second source tolerance 1.5 pips (forex). A delayed or unofficial
feed must be declared with --delayed and is always refused for a trade plan
(analysis only). Forex hours (verify): closed from Friday 17:00 to Sunday
17:00 New York time. Crypto is always open. Stocks are not checked here: use
`/trader-alerts` for market status.

Exit 0: PASS. 1: REFUSE (reasons printed). 2: bad input.
Standard library only, Python 3.9 or newer.
"""

import argparse
import math
import sys
from datetime import datetime, timezone

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None


def parse_time(text):
    dt = datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("time %r has no timezone: use a trailing Z or an offset" % text)
    return dt.astimezone(timezone.utc)


def forex_open(dt_utc):
    """True when the spot forex market is normally open (verify per broker)."""
    if ZoneInfo is None:
        raise ValueError("zoneinfo is not available: cannot check forex hours")
    et = dt_utc.astimezone(ZoneInfo("America/New_York"))
    wd, minutes = et.weekday(), et.hour * 60 + et.minute  # Monday is 0
    if wd == 5:
        return False
    if wd == 4 and minutes >= 17 * 60:
        return False
    if wd == 6 and minutes < 17 * 60:
        return False
    return True


def pip_size(pair):
    return 0.01 if pair.upper().replace("/", "").endswith("JPY") else 0.0001


def finite(name, v):
    if v is None or not math.isfinite(v) or v <= 0:
        raise ValueError("%s must be a finite number greater than 0" % name)
    return v


def check(market, now, quote_time, source, delayed=False, max_age=10.0, pair=None,
          bid=None, ask=None, typical_spread_pips=None, spread_mult=3.0,
          other_source=None, other_mid=None, tolerance_pips=1.5, price=None):
    reasons, notes = [], []
    if not source:
        reasons.append("no source named")
    if delayed:
        reasons.append("feed is delayed or unofficial: analysis only, never a trade plan")
    age = (now - quote_time).total_seconds()
    if age < -2:
        reasons.append("quote time is %.0f seconds in the future: clock or timestamp wrong" % -age)
    elif age > max_age:
        reasons.append("quote is %.0f seconds old, limit %.0f" % (age, max_age))
    notes.append("age %.1f s" % age)

    if market == "forex":
        if not forex_open(now):
            reasons.append("forex market is closed at this time (weekend, verify the broker's hours)")
        ps = pip_size(pair or "EURUSD")
        finite("bid", bid)
        finite("ask", ask)
        if ask < bid:
            reasons.append("ask is below bid: crossed or corrupt quote")
        spread = (ask - bid) / ps
        notes.append("spread %.2f pips" % spread)
        if typical_spread_pips is None:
            reasons.append("no typical spread given: cannot judge whether this spread is normal")
        elif spread > spread_mult * typical_spread_pips:
            reasons.append("spread %.2f pips is more than %.0fx the typical %.2f: news, rollover or bad feed"
                           % (spread, spread_mult, typical_spread_pips))
        mid = (bid + ask) / 2.0
        if other_mid is None:
            notes.append("single source: verified only by the broker feed itself")
        else:
            finite("other-mid", other_mid)
            diff = abs(mid - other_mid) / ps
            notes.append("second source %s differs by %.2f pips" % (other_source or "?", diff))
            if diff > tolerance_pips:
                reasons.append("sources disagree by %.2f pips (tolerance %.2f)" % (diff, tolerance_pips))
    else:
        finite("price", price if price is not None else (bid if bid else None))
        if other_mid is not None:
            p = price if price is not None else bid
            diff_pct = abs(p - other_mid) / other_mid * 100.0
            notes.append("second source differs by %.3f%%" % diff_pct)
            if diff_pct > tolerance_pips:  # for non forex, the tolerance is read as percent
                reasons.append("sources disagree by %.3f%% (tolerance %.3f%%)" % (diff_pct, tolerance_pips))
    return reasons, notes


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--market", required=True, choices=("forex", "crypto", "stock"))
    ap.add_argument("--pair")
    ap.add_argument("--source", required=True)
    ap.add_argument("--quote-time", required=True, help="ISO 8601 with Z or an offset")
    ap.add_argument("--now", help="ISO 8601; default is the computer clock in UTC")
    ap.add_argument("--delayed", action="store_true")
    ap.add_argument("--max-age-s", type=float, default=10.0)
    ap.add_argument("--bid", type=float)
    ap.add_argument("--ask", type=float)
    ap.add_argument("--price", type=float, help="last price for crypto or stocks")
    ap.add_argument("--typical-spread-pips", type=float)
    ap.add_argument("--spread-mult", type=float, default=3.0)
    ap.add_argument("--other-source")
    ap.add_argument("--other-mid", type=float)
    ap.add_argument("--tolerance-pips", type=float, default=1.5,
                    help="forex: pips. crypto and stocks: percent")
    a = ap.parse_args(argv)
    try:
        now = parse_time(a.now) if a.now else datetime.now(timezone.utc)
        reasons, notes = check(a.market, now, parse_time(a.quote_time), a.source, a.delayed,
                               a.max_age_s, a.pair, a.bid, a.ask, a.typical_spread_pips,
                               a.spread_mult, a.other_source, a.other_mid, a.tolerance_pips, a.price)
    except ValueError as e:
        print("datacheck.py: %s" % e, file=sys.stderr)
        return 2
    print("%s: %s from %s at %s" % ("REFUSE" if reasons else "PASS", a.pair or a.market, a.source, a.quote_time))
    for r in reasons:
        print("  refuse: " + r)
    for n in notes:
        print("  note: " + n)
    return 1 if reasons else 0


if __name__ == "__main__":
    sys.exit(main())
