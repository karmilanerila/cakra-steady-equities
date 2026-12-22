# Cakra Steady Equities - predicted-stocks-race-01

[![make.fun · predicted-stocks-race-01](https://make.fun/badge/predicted-stocks-race-01.svg)](https://make.fun/bounty/predicted-stocks-race-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-race-01)
[![rank](https://make.fun/badge/predicted-stocks-race-01/karmilanerila/cakra-steady-equities/rank.svg)](https://make.fun/bounty/predicted-stocks-race-01/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-race-01)
[![reward](https://make.fun/badge/predicted-stocks-race-01/karmilanerila/cakra-steady-equities/reward.svg)](https://make.fun/bounty/predicted-stocks-race-01?utm_source=github&utm_medium=readme&utm_campaign=predicted-stocks-race-01)

Paper-trading US equities bot for the predicted.gg race on make.fun. Scored by
MPPM(gamma=10), so the design is cash-first: steady small positive return with
low variance beats lottery exposure.

> Paper trading only on predicted.gg; no real money is deposited or at risk.

## Strategy
- Basket: SPY 8%, QQQ 6%, AAPL/MSFT/AMZN/META 5% each of equity (34% deployed cap, 66% cash).
- Market orders tagged `mf1.<commit8>.<n>` with a persistent sequence.
- Take profit +0.15% / stop -0.12% on total equity, flatten before the 21:00 UTC session close.
- `PREDICTED.json` holds the signed bind-by-receipt for the fresh race agent.

## Run
Sandbox: `python3 main.py` copies PREDICTED.json to /output.
Live bot: `CT_API_KEY=... RACE_COMMIT8=........ python3 python/main.py` (ONCE=1 for one cycle).
Credentials come from the environment only and are never committed.
