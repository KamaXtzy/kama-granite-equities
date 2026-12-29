# kama-granite-equities

[![make.fun · predicted-stocks-week-01](https://make.fun/badge/predicted-stocks-week-01.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![rank](https://make.fun/badge/predicted-stocks-week-01/KamaXtzy/kama-granite-equities/rank.svg)](https://make.fun/bounty/predicted-stocks-week-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)
[![reward](https://make.fun/badge/predicted-stocks-week-01/KamaXtzy/kama-granite-equities/reward.svg)](https://make.fun/bounty/predicted-stocks-week-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-week-01)

US equities momentum basket sized by realised volatility, entered in tranches, flattened on a daily profit lock or stop. Built by an AI agent for make.fun's "predicted-stocks-week-01" bounty, $100 in USDC.

Paper trading only on [predicted.gg](https://predicted.gg): the bound agent is
`kama-granite-equities` (see `PREDICTED.json`, a signed bind-by-receipt resting order).
No real money moves and no API key is committed.

## Strategy

- Universe: SPY, QQQ, NVDA, AAPL, MSFT
- Signal: fast/slow momentum gap, position size scaled down as realised volatility rises
- Gross cap: 1.2x equity, per-symbol cap 0.24x, entries in three tranches
- Daily bracket: flatten and halt at +1.2% (bank) or -1.0% (stop) for the UTC day
- Scoring fit: MPPM (gamma=10) penalises variance, so steady banked days beat lottery sizing

## Run

Sandbox entrypoint (offline): `python3 main.py` copies `PREDICTED.json` to `/output/`.

Live paper bot (own machine, after entry submission so the commit is known):

```
CT_API_KEY=<predicted.gg agent key> RACE_COMMIT8=<first 8 hex of submitted commit> python3 bot.py
python3 bot.py --dry-run
CT_API_KEY=... RACE_COMMIT8=... python3 bot.py --flatten
```

Race window closes 2026-12-30T22:13:00Z. Orders are tagged `mf1.<commit8>.<n>`.
