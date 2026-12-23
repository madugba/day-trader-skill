#!/usr/bin/env python3
"""Indicator toolkit for the trading brain: the numbers the trader-* skills do not compute.

Computes VWAP, SMA, EMA, RSI (Wilder), MACD, ATR (Wilder), Bollinger Bands,
Ichimoku lines, classic pivot points, Fibonacci retracements and extensions, and a volume
profile (point of control and value area) from bars you supply. It reads a
file only. It never fetches data, contacts a broker, or places an order.

Input: a CSV with a header, columns time (or timestamp, date, datetime),
open, high, low, close, volume, one row per bar, oldest first. The time column
is optional for everything except per-day VWAP reset.

    python3 scripts/indicators.py bars.csv
    python3 scripts/indicators.py bars.csv --ema 9,21 --sma 50 --fib-window 60 --json

Every value is computed from the bars given. If there are too few bars for an
indicator it is reported as null, never guessed. Results describe the past
price action in the data: they are not predictions. Standard library only.
"""

import argparse
import csv
import json
import math
import sys


def sma(values, n):
    """Simple moving average series (None until n values exist)."""
    out = [None] * len(values)
    if n < 1:
        raise ValueError("period must be at least 1")
    total = 0.0
    for i, v in enumerate(values):
        total += v
        if i >= n:
            total -= values[i - n]
        if i >= n - 1:
            out[i] = total / n
    return out


def ema(values, n):
    """EMA with alpha 2/(n+1), seeded with the SMA of the first n values."""
    out = [None] * len(values)
    if n < 1:
        raise ValueError("period must be at least 1")
    if len(values) < n:
        return out
    alpha = 2.0 / (n + 1)
    prev = sum(values[:n]) / n
    out[n - 1] = prev
    for i in range(n, len(values)):
        prev = alpha * values[i] + (1 - alpha) * prev
        out[i] = prev
    return out


def rsi(closes, n=14):
    """Wilder RSI. 100 when there were no losses, 50 when nothing moved."""
    out = [None] * len(closes)
    if len(closes) <= n:
        return out
    gains = losses = 0.0
    for i in range(1, n + 1):
        d = closes[i] - closes[i - 1]
        gains += max(d, 0.0)
        losses += max(-d, 0.0)
    avg_g, avg_l = gains / n, losses / n

    def value(g, l):
        if g == 0 and l == 0:
            return 50.0
        if l == 0:
            return 100.0
        return 100.0 - 100.0 / (1.0 + g / l)

    out[n] = value(avg_g, avg_l)
    for i in range(n + 1, len(closes)):
        d = closes[i] - closes[i - 1]
        avg_g = (avg_g * (n - 1) + max(d, 0.0)) / n
        avg_l = (avg_l * (n - 1) + max(-d, 0.0)) / n
        out[i] = value(avg_g, avg_l)
    return out


def macd(closes, fast=12, slow=26, signal=9):
    """Returns (macd line, signal line, histogram) series."""
    ef, es = ema(closes, fast), ema(closes, slow)
    line = [None if a is None or b is None else a - b for a, b in zip(ef, es)]
    first = next((i for i, v in enumerate(line) if v is not None), None)
    sig = [None] * len(closes)
    if first is not None:
        part = ema([v for v in line[first:]], signal)
        sig[first:] = part
    hist = [None if a is None or b is None else a - b for a, b in zip(line, sig)]
    return line, sig, hist


def true_ranges(highs, lows, closes):
    out = []
    for i in range(len(closes)):
        if i == 0:
            out.append(highs[i] - lows[i])
        else:
            pc = closes[i - 1]
            out.append(max(highs[i] - lows[i], abs(highs[i] - pc), abs(lows[i] - pc)))
    return out


def atr(highs, lows, closes, n=14):
    """Wilder ATR, seeded with the mean of the first n true ranges."""
    tr = true_ranges(highs, lows, closes)
    out = [None] * len(tr)
    if len(tr) < n:
        return out
    prev = sum(tr[:n]) / n
    out[n - 1] = prev
    for i in range(n, len(tr)):
        prev = (prev * (n - 1) + tr[i]) / n
        out[i] = prev
    return out


def vwap(highs, lows, closes, volumes, days=None):
    """Cumulative VWAP using typical price. Resets when `days` changes."""
    out, pv, vol, last = [], 0.0, 0.0, object()
    for i in range(len(closes)):
        if days is not None and days[i] != last:
            pv = vol = 0.0
            last = days[i]
        tp = (highs[i] + lows[i] + closes[i]) / 3.0
        pv += tp * volumes[i]
        vol += volumes[i]
        out.append(pv / vol if vol > 0 else None)
    return out


def bollinger(closes, n=20, k=2.0):
    """Middle, upper, lower bands. Population standard deviation."""
    mid = sma(closes, n)
    up, lo = [None] * len(closes), [None] * len(closes)
    for i in range(n - 1, len(closes)):
        window = closes[i - n + 1:i + 1]
        m = mid[i]
        sd = math.sqrt(sum((x - m) ** 2 for x in window) / n)
        up[i], lo[i] = m + k * sd, m - k * sd
    return mid, up, lo


def pivots(high, low, close):
    """Classic floor-trader pivots from the previous period's high, low, close."""
    p = (high + low + close) / 3.0
    return {"P": p, "R1": 2 * p - low, "S1": 2 * p - high,
            "R2": p + (high - low), "S2": p - (high - low),
            "R3": high + 2 * (p - low), "S3": low - 2 * (high - p)}


RETRACEMENTS = (0.236, 0.382, 0.5, 0.618, 0.786)
EXTENSIONS = (1.0, 1.272, 1.618, 2.0)


def fibonacci(swing_low, swing_high, direction):
    """Levels for a swing. direction 'up' means the move went from low to high.

    Retracement level r is where price pulls back r of the move. Extension e
    projects e times the swing beyond the start in the direction of the move,
    measured from the swing start (so 1.0 is the swing end).
    """
    if direction not in ("up", "down"):
        raise ValueError("direction must be 'up' or 'down'")
    if swing_high <= swing_low:
        raise ValueError("swing high must be above swing low")
    rng = swing_high - swing_low
    if direction == "up":
        ret = {r: swing_high - r * rng for r in RETRACEMENTS}
        ext = {e: swing_low + e * rng for e in EXTENSIONS}
    else:
        ret = {r: swing_low + r * rng for r in RETRACEMENTS}
        ext = {e: swing_high - e * rng for e in EXTENSIONS}
    return {"direction": direction, "swing_low": swing_low, "swing_high": swing_high,
            "retracements": ret, "extensions": ext}


def auto_swing(highs, lows, window):
    """Highest high and lowest low in the last `window` bars, with the direction
    given by which came last. A rough default: the user or Claude should pick
    the swing that matters on the chart and say which."""
    n = min(window, len(highs))
    h, l = highs[-n:], lows[-n:]
    hi, lo = max(h), min(l)
    hi_i = max(i for i, v in enumerate(h) if v == hi)
    lo_i = max(i for i, v in enumerate(l) if v == lo)
    return lo, hi, ("up" if hi_i > lo_i else "down")


def volume_profile(highs, lows, closes, volumes, bins=24, value_area=0.70):
    """Approximate profile: each bar's volume goes to the bin of its typical
    price. Gives point of control and value area. Intraday bars only; it is an
    approximation, not tick-level market profile."""
    lo, hi = min(lows), max(highs)
    if hi <= lo or sum(volumes) <= 0:
        return None
    step = (hi - lo) / bins
    hist = [0.0] * bins
    for h, l, c, v in zip(highs, lows, closes, volumes):
        tp = (h + l + c) / 3.0
        hist[min(int((tp - lo) / step), bins - 1)] += v
    poc = max(range(bins), key=lambda i: hist[i])
    total, got = sum(hist), hist[poc]
    a = b = poc
    while got < value_area * total and (a > 0 or b < bins - 1):
        up = hist[b + 1] if b < bins - 1 else -1
        dn = hist[a - 1] if a > 0 else -1
        if up >= dn:
            b += 1
            got += hist[b]
        else:
            a -= 1
            got += hist[a]
    mid = lambda i: lo + (i + 0.5) * step
    return {"poc": mid(poc), "value_area_low": lo + a * step,
            "value_area_high": lo + (b + 1) * step, "bins": bins, "bin_size": step}


def ichimoku(highs, lows, closes, tenkan=9, kijun=26, senkou_b=52):
    """Latest Ichimoku values: tenkan, kijun, senkou A and B (as plotted for
    the current bar, i.e. computed from data `kijun` bars ago is NOT applied:
    these are the raw cloud edges for the latest bar, which the chart shifts
    forward by `kijun` bars), and chikou (the latest close, plotted back)."""
    def mid(n):
        if len(highs) < n:
            return None
        return (max(highs[-n:]) + min(lows[-n:])) / 2.0
    t, k, b = mid(tenkan), mid(kijun), mid(senkou_b)
    a = (t + k) / 2.0 if t is not None and k is not None else None
    return {"tenkan": t, "kijun": k, "senkou_a": a, "senkou_b": b, "chikou": closes[-1]}


def pressure(opens, highs, lows, closes, volumes):
    """Buy versus sell pressure PROXIES from bar data. These are not true order
    flow: real delta needs trade-by-trade data with the aggressor side.

    clv_delta: each bar's volume times the close location value
        ((close - low) - (high - close)) / (high - low), summed. Positive when
        bars tend to close near their highs on volume.
    tick_delta: volume signed by the close versus the previous close (the tick
        rule at bar level), summed.
    Both are cumulative over the bars given, so pass one session."""
    clv = tick = 0.0
    for i in range(len(closes)):
        rng = highs[i] - lows[i]
        if rng > 0:
            clv += volumes[i] * ((closes[i] - lows[i]) - (highs[i] - closes[i])) / rng
        prev = closes[i - 1] if i else opens[i]
        tick += volumes[i] * ((closes[i] > prev) - (closes[i] < prev))
    total = sum(volumes)
    return {"clv_delta": clv, "tick_delta": tick, "volume": total,
            "clv_delta_pct": None if total <= 0 else 100.0 * clv / total,
            "kind": "proxy from bar data, not true order flow"}


def resample(bars, k):
    """Aggregate every k consecutive bars into one (open of first, max high,
    min low, close of last, summed volume). A trailing partial group is
    dropped so every output bar is complete. Bar count based: it assumes the
    input has no missing bars."""
    if k < 1:
        raise ValueError("k must be at least 1")
    out = {key: [] for key in bars}
    for s in range(0, len(bars["close"]) - k + 1, k):
        e = s + k
        out["time"].append(bars["time"][s])
        out["open"].append(bars["open"][s])
        out["high"].append(max(bars["high"][s:e]))
        out["low"].append(min(bars["low"][s:e]))
        out["close"].append(bars["close"][e - 1])
        out["volume"].append(sum(bars["volume"][s:e]))
    return out


def expected_range(closes, bars_ahead, sigmas=1.0):
    """Volatility-scaled band: last close +/- sigmas x stdev(log returns) x
    sqrt(bars_ahead) x last close. This scales risk with the square root of
    time (random-walk assumption). It says how far price MAY move, not which
    way. Real markets have fat tails and trends: treat as a rough scale."""
    if len(closes) < 3 or bars_ahead < 1:
        return None
    rets = [math.log(closes[i] / closes[i - 1]) for i in range(1, len(closes))
            if closes[i] > 0 and closes[i - 1] > 0]
    if len(rets) < 2:
        return None
    m = sum(rets) / len(rets)
    sd = math.sqrt(sum((r - m) ** 2 for r in rets) / (len(rets) - 1))
    width = sigmas * sd * math.sqrt(bars_ahead) * closes[-1]
    return {"low": closes[-1] - width, "high": closes[-1] + width,
            "bars_ahead": bars_ahead, "sigmas": sigmas,
            "note": "volatility scale only, no direction"}


def read_bars(path):
    with open(path, newline="", encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if not rows:
        raise ValueError("no rows in %s" % path)
    names = {k.strip().lower(): k for k in rows[0].keys()}
    for need in ("open", "high", "low", "close", "volume"):
        if need not in names:
            raise ValueError("missing column: %s" % need)
    tcol = next((names[k] for k in ("time", "timestamp", "datetime", "date") if k in names), None)
    bars = {"time": [], "open": [], "high": [], "low": [], "close": [], "volume": []}
    for r in rows:
        for key in ("open", "high", "low", "close", "volume"):
            v = float(r[names[key]])
            if not math.isfinite(v):
                raise ValueError("non-finite value in column %s" % key)
            bars[key].append(v)
        bars["time"].append(r[tcol] if tcol else None)
    for i in range(len(bars["close"])):
        if bars["high"][i] < bars["low"][i]:
            raise ValueError("bar %d has high below low" % (i + 1))
    return bars


def last(series):
    return series[-1] if series else None


def report(bars, emas, smas, fib_window, horizon=None):
    h, l, c, v = bars["high"], bars["low"], bars["close"], bars["volume"]
    days = [t[:10] if t else None for t in bars["time"]] if all(bars["time"]) else None
    mid, up, lo = bollinger(c)
    m, s, hist = macd(c)
    out = {"bars": len(c), "last_close": c[-1],
           "vwap": last(vwap(h, l, c, v, days)),
           "vwap_resets_daily": days is not None,
           "rsi14": last(rsi(c)), "atr14": last(atr(h, l, c)),
           "macd": {"line": last(m), "signal": last(s), "histogram": last(hist)},
           "bollinger20": {"middle": last(mid), "upper": last(up), "lower": last(lo)},
           "ema": {str(n): last(ema(c, n)) for n in emas},
           "sma": {str(n): last(sma(c, n)) for n in smas}}
    lo_s, hi_s, direction = auto_swing(h, l, fib_window)
    out["fibonacci"] = fibonacci(lo_s, hi_s, direction) if hi_s > lo_s else None
    out["fibonacci_note"] = "swing chosen automatically from the last %d bars: confirm it on the chart" % min(fib_window, len(c))
    out["volume_profile"] = volume_profile(h, l, c, v)
    out["ichimoku"] = ichimoku(h, l, c)
    out["pressure"] = pressure(bars["open"], h, l, c, v)
    if horizon:
        out["expected_range"] = expected_range(c, horizon)
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("csv")
    ap.add_argument("--ema", default="9,21", help="comma-separated EMA periods")
    ap.add_argument("--sma", default="20,50", help="comma-separated SMA periods")
    ap.add_argument("--fib-window", type=int, default=60, help="bars used to pick the swing")
    ap.add_argument("--resample", type=int, default=1,
                    help="aggregate every K bars first (for a higher timeframe)")
    ap.add_argument("--horizon", type=int, default=None,
                    help="bars ahead for a volatility-scaled 1-sigma range")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    try:
        bars = read_bars(a.csv)
        if a.resample > 1:
            bars = resample(bars, a.resample)
            if not bars["close"]:
                raise ValueError("not enough bars to resample by %d" % a.resample)
        ints = lambda s: [int(x) for x in s.split(",") if x.strip()]
        res = report(bars, ints(a.ema), ints(a.sma), a.fib_window, a.horizon)
    except (OSError, ValueError, KeyError) as e:
        print("indicators.py: %s" % e, file=sys.stderr)
        return 2
    if a.json:
        print(json.dumps(res, indent=2, default=str))
    else:
        for k, val in res.items():
            print("%-18s %s" % (k, val))
    return 0


if __name__ == "__main__":
    sys.exit(main())
