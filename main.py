#!/usr/bin/env python3
"""Deterministic EMA paper-trading bot for make.fun solana-bars-1h.

Protocol (bars-replay/v1, JSON lines on stdin/stdout):
  in : {"type":"hello", ...}                 -> out {"type":"hello", ...}
  in : {"type":"batch","bars":[{bar}, ...]}  -> out {"type":"orders","orders":[...]}
  in : {"type":"bar", ...single bar...}      -> out {"type":"orders","orders":[...]}
Each bar carries a close price (close/c/price). Strategy: EMA(5) vs EMA(20)
crossover on hourly closes; long-only, target-weight orders, no randomness,
no network, no wall clock -> deterministic replay.

Parameter notes (verified on synthetic down/up/down replay, 110 bars):
  FAST=5 reacts within a few hourly bars; SLOW=20 needs a full day of bars
  before the first order, which avoids trading on an unseeded EMA. The
  crossover lags turning points by several bars by construction -- that lag
  is the cost of staying flat through sustained downtrends, where the
  long/flat rule beat buy-and-hold in testing. LONG_WEIGHT=0.95 keeps a 5%
  cash buffer for fees/slippage in paper accounting.
"""
import json
import math
import sys

FAST, SLOW = 5, 20
LONG_WEIGHT = 0.95   # fraction of paper capital when trend is up
FLAT_WEIGHT = 0.0     # cash when trend is down (beat buy-and-hold in drops)
CLOSE_KEYS = ("close", "c", "price", "close_price")
SYMBOL = "SOL"


def extract_close(bar):
    """Return a positive finite close price from a bar dict, else None."""
    if not isinstance(bar, dict):
        return None
    for key in CLOSE_KEYS:
        value = bar.get(key)
        if value is None or isinstance(value, bool):
            continue
        try:
            close = float(value)
        except (TypeError, ValueError):
            continue
        if math.isfinite(close) and close > 0:
            return close
        return None
    return None


def ema_update(previous, close, period):
    """One EMA step; seeds with the first close so replay is deterministic."""
    if previous is None:
        return close
    k = 2.0 / (period + 1)
    return close * k + previous * (1 - k)


class EmaBot:
    def __init__(self):
        self.fast = None
        self.slow = None
        self.count = 0
        self.weight = FLAT_WEIGHT

    def on_bar(self, bar):
        close = extract_close(bar)
        if close is None:
            return []
        self.count += 1
        self.fast = ema_update(self.fast, close, FAST)
        self.slow = ema_update(self.slow, close, SLOW)
        if self.count < SLOW:
            return []
        target = LONG_WEIGHT if self.fast > self.slow else FLAT_WEIGHT
        if target == self.weight:
            return []
        self.weight = target
        return [{"symbol": SYMBOL, "side": "buy" if target > 0 else "sell",
                 "target_weight": target, "type": "market"}]


def main():
    bot = EmaBot()
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(msg, dict):
            continue
        kind = msg.get("type")
        if kind == "hello":
            print(json.dumps({"type": "hello", "name": "ema-solana-1h",
                              "strategy": "ema5-ema20-long-flat"}), flush=True)
        elif kind == "batch":
            orders = []
            for bar in msg.get("bars", []):
                orders.extend(bot.on_bar(bar))
            print(json.dumps({"type": "orders", "orders": orders}), flush=True)
        elif kind == "bar":
            print(json.dumps({"type": "orders", "orders": bot.on_bar(msg)}), flush=True)


if __name__ == "__main__":
    main()
