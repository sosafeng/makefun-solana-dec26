import json
import subprocess
import sys
import unittest
from pathlib import Path

MAIN = Path(__file__).with_name("main.py")


def run_bot(messages):
    proc = subprocess.run(
        [sys.executable, str(MAIN)],
        input="\n".join(json.dumps(m) for m in messages) + "\n",
        capture_output=True, text=True, timeout=10, check=True,
    )
    return [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]


class TestEmaBot(unittest.TestCase):
    def test_hello_handshake(self):
        out = run_bot([{"type": "hello"}])
        self.assertEqual(out[0]["type"], "hello")
        self.assertEqual(out[0]["name"], "ema-solana-1h")

    def test_uptrend_goes_long(self):
        bars = [{"close": 100.0 + i} for i in range(30)]
        out = run_bot([{"type": "hello"}, {"type": "batch", "bars": bars}])
        orders = out[1]["orders"]
        self.assertTrue(orders, "expected a buy order in a steady uptrend")
        self.assertEqual(orders[-1]["side"], "buy")
        self.assertEqual(orders[-1]["target_weight"], 0.95)

    def test_downtrend_stays_flat(self):
        bars = [{"close": 200.0 - i} for i in range(30)]
        out = run_bot([{"type": "hello"}, {"type": "batch", "bars": bars}])
        self.assertEqual(out[1]["orders"], [])

    def test_deterministic_replay(self):
        bars = [{"close": 100.0 + (i % 7)} for i in range(40)]
        msgs = [{"type": "hello"}, {"type": "batch", "bars": bars}]
        self.assertEqual(run_bot(msgs), run_bot(msgs))

    def test_ignores_garbage_lines(self):
        proc = subprocess.run(
            [sys.executable, str(MAIN)],
            input='not json\n{"type":"hello"}\n',
            capture_output=True, text=True, timeout=10, check=True,
        )
        self.assertIn('"hello"', proc.stdout)


if __name__ == "__main__":
    unittest.main()
