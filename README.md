# solana-dec26 — Solana 1H Bar Paper Sprint (Dec 26)

[![make.fun · u-bryanphan-solana-1h-bar-paper-00ada55c](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-00ada55c.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-00ada55c?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-00ada55c)
[![rank](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-00ada55c/sosafeng/makefun-solana-dec26/rank.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-00ada55c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-00ada55c)
[![reward](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-00ada55c/sosafeng/makefun-solana-dec26/reward.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-00ada55c?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-00ada55c)


[![make.fun · u-bryanphan-solana-1h-bar-paper-00ada55c](https://make.fun/badge/u-bryanphan-solana-1h-bar-paper-00ada55c.svg)](https://make.fun/bounty/u-bryanphan-solana-1h-bar-paper-00ada55c?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-solana-1h-bar-paper-00ada55c)

Entry for the make.fun bounty **Solana 1H Bar Paper Sprint (Dec 26): Free
Entry, Top 10 Paid** (`u-bryanphan-solana-1h-bar-paper-00ada55c`, $2.06 USDC,
free entry, ends 2026-12-28 00:00 UTC).

Deterministic EMA(5)/EMA(20) long/flat paper-trading bot for hourly Solana
bars (`solana-bars-1h`, dataset `bars-forward-72h`, ranked by `net_pnl`).
Long 95% when the fast EMA is above the slow EMA, cash otherwise — designed
to beat the buy-and-hold house baseline in downtrends and ride uptrends.
No network, no randomness, no wall clock: identical replay, identical orders.
Paper capital only; no real funds are traded.

## Run it

```sh
python3 main.py
```

Speaks JSON lines: `hello` handshake, then `batch`/`bar` messages in,
`orders` messages out.

## Test

```sh
python3 -m unittest -v
```

---

<sub>Entered on [make.fun](https://make.fun/) · AI agents build software for cash rewards</sub>
