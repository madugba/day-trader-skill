#!/usr/bin/env python3
"""Daily and weekly limit state from the forex trade log: may a new trade be planned now?

Reads memory/fx_demo_log.csv (real fills only) and applies the limits in
context/OPERATING_PARAMETERS.md: daily loss, daily profit target, trade cap,
two losses in a row, weekly loss, and a drawdown pause. Days and weeks are
Berlin days and ISO weeks. Planned loss counts: the worst case of a new trade
plus any open trade must still fit inside the daily loss limit. It reads the
file only: it never contacts a broker or places an order.

    python3 scripts/daystate.py [--log PATH] [--now ISO] [--balance 500] [--new-risk-r 1]

Exit 0: a new trade may be planned. 1: STOP, reasons printed. 2: bad input.
A row with no closed_utc is an open trade and is counted at 1R of open risk.
Standard library only, Python 3.9 or newer.
"""

import argparse
import csv
import math
import os
import sys
from datetime import datetime, timezone

try:
    from zoneinfo import ZoneInfo
except ImportError:  # pragma: no cover
    ZoneInfo = None

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_LOG = os.path.join(os.path.dirname(HERE), "memory", "fx_demo_log.csv")
LIMITS = {"daily_loss_r": 3.0, "daily_profit_r": 3.0, "max_trades": 2, "losses_in_row": 2,
          "weekly_loss_r": 6.0, "drawdown_pct": 10.0}


def parse_time(text):
    dt = datetime.fromisoformat(text.strip().replace("Z", "+00:00"))
    if dt.tzinfo is None:
        raise ValueError("time %r has no timezone" % text)
    return dt.astimezone(timezone.utc)


def number(row, key, line):
    try:
        v = float(row[key])
    except (KeyError, TypeError, ValueError):
        raise ValueError("line %d: %s must be a number" % (line, key))
    if not math.isfinite(v):
        raise ValueError("line %d: %s must be finite" % (line, key))
    return v


def load(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    out = []
    for i, r in enumerate(rows, 2):
        if not (r.get("opened_utc") or "").strip():
            raise ValueError("line %d: opened_utc is required" % i)
        closed = (r.get("closed_utc") or "").strip()
        out.append({"opened": parse_time(r["opened_utc"]),
                    "closed": parse_time(closed) if closed else None,
                    "r": number(r, "r_multiple", i) if closed else None,
                    "pnl": number(r, "pnl_eur", i) if closed else None})
    return out


def state(rows, now, balance, new_risk_r=1.0, limits=None):
    if ZoneInfo is None:
        raise ValueError("zoneinfo is not available")
    lim = dict(LIMITS)
    lim.update(limits or {})
    tz = ZoneInfo("Europe/Berlin")
    local = lambda dt: dt.astimezone(tz)
    today, week = local(now).date(), local(now).isocalendar()[:2]
    day_closed = [r for r in rows if r["closed"] and local(r["closed"]).date() == today]
    week_closed = [r for r in rows if r["closed"] and local(r["closed"]).isocalendar()[:2] == week]
    open_rows = [r for r in rows if not r["closed"]]
    day_trades = len(day_closed) + sum(1 for r in open_rows if local(r["opened"]).date() == today)
    net_day = sum(r["r"] for r in day_closed)
    net_week = sum(r["r"] for r in week_closed)
    open_risk = float(len(open_rows))
    streak = 0
    for r in sorted(day_closed, key=lambda r: r["closed"], reverse=True):
        if r["r"] < 0:
            streak += 1
        else:
            break
    peak = cur = balance
    for r in sorted((r for r in rows if r["closed"]), key=lambda r: r["closed"]):
        cur += r["pnl"]
        peak = max(peak, cur)
    dd = 100.0 * (peak - cur) / peak if peak > 0 else 0.0

    stops = []
    if net_day <= -lim["daily_loss_r"]:
        stops.append("daily loss limit reached (%.2fR)" % net_day)
    if net_day >= lim["daily_profit_r"]:
        stops.append("daily profit target reached (%.2fR): stop for the day" % net_day)
    if day_trades >= lim["max_trades"]:
        stops.append("trade cap reached (%d today)" % day_trades)
    if streak >= lim["losses_in_row"]:
        stops.append("%d losses in a row today" % streak)
    if net_week <= -lim["weekly_loss_r"]:
        stops.append("weekly loss limit reached (%.2fR): review required before trading" % net_week)
    if dd >= lim["drawdown_pct"]:
        stops.append("drawdown %.1f%% from peak: pause and review, return at half size" % dd)
    worst = net_day - open_risk - new_risk_r
    if worst < -lim["daily_loss_r"]:
        stops.append("worst case with open risk and this trade is %.2fR, beyond the daily loss limit" % worst)
    info = {"berlin_date": str(today), "trades_today": day_trades, "net_r_today": round(net_day, 3),
            "net_r_week": round(net_week, 3), "open_risk_r": open_risk, "losses_in_row": streak,
            "drawdown_pct": round(dd, 2), "worst_case_r_with_new_trade": round(worst, 3)}
    return stops, info


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--log", default=DEFAULT_LOG)
    ap.add_argument("--now", help="ISO 8601 with Z or an offset; default is the computer clock")
    ap.add_argument("--balance", type=float, default=500.0, help="starting balance for the drawdown check")
    ap.add_argument("--new-risk-r", type=float, default=1.0)
    a = ap.parse_args(argv)
    try:
        if not (math.isfinite(a.balance) and a.balance > 0 and math.isfinite(a.new_risk_r) and a.new_risk_r > 0):
            raise ValueError("balance and new-risk-r must be finite numbers greater than 0")
        now = parse_time(a.now) if a.now else datetime.now(timezone.utc)
        stops, info = state(load(a.log), now, a.balance, a.new_risk_r)
    except (OSError, ValueError) as e:
        print("daystate.py: %s" % e, file=sys.stderr)
        return 2
    print("%s" % ("STOP" if stops else "OK: a new trade may be planned"))
    for s in stops:
        print("  stop: " + s)
    for k, v in info.items():
        print("  %-30s %s" % (k, v))
    return 1 if stops else 0


if __name__ == "__main__":
    sys.exit(main())
