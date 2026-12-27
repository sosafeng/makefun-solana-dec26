#!/usr/bin/env python3
"""Deterministic EMA paper-trading bot for make.fun solana-bars-1h.

Protocol (bars-replay/v1, JSON lines on stdin/stdout):
  in : {"type":"hello", ...}                 -> out {"type":"hello", ...}
  in : {"type":"batch","bars":[{bar}, ...]}  -> out {"type":"orders","orders":[...]}
  in : {"type":"bar", ...single bar...}      -> out {"type":"orders","orders":[...]}
Each bar carries a close price (close/c/price). Strategy: EMA(5) vs EMA(20)
crossover on hourly closes; long-only, target-weight orders, no randomness,
no network, no wall clock -> deterministic replay.
"""
import json
import sys

FAST, SLOW = 5, 20
LONG_WEIGHT = 0.95   # fraction of paper capital when trend is up
FLAT_WEIGHT = 0.0     # cash when trend is down (beat buy-and-hold in drops)


class EmaBot:
    def __init__(self):
        self.fast = None
        self.slow = None
        self.count = 0
        self.weight = FLAT_WEIGHT

    def on_bar(self, bar):
        close = None
        for key in ("close", "c", "price", "close_price"):
            if isinstance(bar, dict) and bar.get(key) is not None:
                close = float(bar[key])
                break
        if close is None or close <= 0:
            return []
        self.count += 1
        kf, ks = 2.0 / (FAST + 1), 2.0 / (SLOW + 1)
        self.fast = close if self.fast is None else close * kf + self.fast * (1 - kf)
        self.slow = close if self.slow is None else close * ks + self.slow * (1 - ks)
        if self.count < SLOW:
            return []
        target = LONG_WEIGHT if self.fast > self.slow else FLAT_WEIGHT
        if target == self.weight:
            return []
        self.weight = target
        return [{"symbol": "SOL", "side": "buy" if target > 0 else "sell",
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
