# Pump Momentum Sprint Bot

[![make.fun · u-bryanphan-pump-fun-6h-paper-sprint-dec-21-e01d521a](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-21-e01d521a.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-21-e01d521a?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-21-e01d521a)
[![rank](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-21-e01d521a/lhy951lhy-cell/makefun-pump-momentum-sprint/rank.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-21-e01d521a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-21-e01d521a)
[![reward](https://make.fun/badge/u-bryanphan-pump-fun-6h-paper-sprint-dec-21-e01d521a/lhy951lhy-cell/makefun-pump-momentum-sprint/reward.svg)](https://make.fun/bounty/u-bryanphan-pump-fun-6h-paper-sprint-dec-21-e01d521a?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-pump-fun-6h-paper-sprint-dec-21-e01d521a)

Deterministic paper-trading bot for the make.fun Pump.fun 6H Paper Sprint
(pumpfun-replay/v2). Paper money only; no real funds.

Strategy: momentum entry on coins with real traction (>=15 trades, >=2 SOL
real reserves, price up 8%-250% from first sighting), 0.03 SOL per coin,
max 30 entries then stop, +60% take-profit, -25% stop-loss, ~4000-slot
time stop. Offline simulation on the dev dataset: +0.04 SOL, 30 round
trips, max drawdown under 1% (approximation, not the official grader).

## Run it

```sh
python3 main.py
```

The bot speaks the agent-fun/replay/v2 protocol on stdin/stdout via the
vendored official SDK shim in `vendor/makefun_bot.py`.
