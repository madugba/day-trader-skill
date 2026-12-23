#!/usr/bin/env python3
"""Method scorecard: measured hit rates of each analysis method from recorded trades.

Reads memory/method_scorecard.csv, one row per (closed trade, method). It
reports, for each method and vote, the sample size, hit rate with a Wilson 95%
interval, and mean R. Under 30 trades a result is labelled too few to
conclude. Paper and live rows are separate (column mode). It never invents
rows, never fetches data and never contacts a broker.

    python3 scripts/scorecard.py [path] [--mode paper|live] [--json]

Columns: trade_id,date,mode,market,symbol,direction,method,vote,outcome,r_multiple
  mode: paper|live   vote: aligned|against|neutral   outcome: win|loss|scratch
Standard library only.
"""

import argparse
import csv
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(os.path.dirname(HERE), "memory", "method_scorecard.csv")
COLUMNS = ["trade_id", "date", "mode", "market", "symbol", "direction", "method",
           "vote", "outcome", "r_multiple"]
MIN_N = 30


def wilson(wins, n, z=1.96):
    """Wilson score interval for a proportion."""
    if n == 0:
        return None
    p = wins / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - m) / d, (c + m) / d)


def load(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rd = csv.DictReader(fh)
        if rd.fieldnames != COLUMNS:
            raise ValueError("header must be: " + ",".join(COLUMNS))
        rows = list(rd)
    for i, r in enumerate(rows, 2):
        if r["mode"] not in ("paper", "live"):
            raise ValueError("line %d: mode must be paper or live" % i)
        if r["vote"] not in ("aligned", "against", "neutral"):
            raise ValueError("line %d: bad vote" % i)
        if r["outcome"] not in ("win", "loss", "scratch"):
            raise ValueError("line %d: bad outcome" % i)
        try:
            r["r"] = float(r["r_multiple"])
        except ValueError:
            raise ValueError("line %d: r_multiple must be a number" % i)
        if not math.isfinite(r["r"]):
            raise ValueError("line %d: r_multiple must be finite" % i)
    return rows


def summarize(rows, mode=None):
    groups = {}
    for r in rows:
        if mode and r["mode"] != mode:
            continue
        groups.setdefault((r["mode"], r["method"], r["vote"]), []).append(r)
    out = []
    for (m, method, vote), g in sorted(groups.items()):
        wins = sum(1 for r in g if r["outcome"] == "win")
        losses = sum(1 for r in g if r["outcome"] == "loss")
        decided = wins + losses
        ci = wilson(wins, decided)
        out.append({"mode": m, "method": method, "vote": vote, "trades": len(g),
                    "wins": wins, "losses": losses, "scratches": len(g) - decided,
                    "hit_rate": None if decided == 0 else wins / decided,
                    "ci95": ci, "mean_r": sum(r["r"] for r in g) / len(g),
                    "status": "ok" if len(g) >= MIN_N else "too few to conclude"})
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("path", nargs="?", default=DEFAULT)
    ap.add_argument("--mode", choices=("paper", "live"))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        rows = load(a.path)
    except (OSError, ValueError) as e:
        print("scorecard.py: %s" % e, file=sys.stderr)
        return 2
    res = summarize(rows, a.mode)
    if a.json:
        print(json.dumps(res, indent=2))
        return 0
    if not res:
        print("NO DATA: no recorded trades yet. No method has a measured hit rate.")
        return 0
    for s in res:
        hr = "n/a" if s["hit_rate"] is None else "%.0f%%" % (100 * s["hit_rate"])
        ci = "" if s["ci95"] is None else " (95%% CI %.0f%% to %.0f%%)" % (100 * s["ci95"][0], 100 * s["ci95"][1])
        print("%-5s %-22s %-8s n=%-3d hit %s%s mean R %.2f [%s]" % (
            s["mode"], s["method"], s["vote"], s["trades"], hr, ci, s["mean_r"], s["status"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
