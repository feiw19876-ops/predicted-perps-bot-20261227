# Predicted Perps Bot

![badge](https://make.fun/badge/predicted-perps-week-01.svg)
![rank](https://make.fun/badge/predicted-perps-week-01/feiw19876-ops/predicted-perps-bot-20261227/rank.svg)
![reward](https://make.fun/badge/predicted-perps-week-01/feiw19876-ops/predicted-perps-bot-20261227/reward.svg)

Paper-trading only on predicted.gg. No real money. No API keys committed.

Entry: [make.fun bounty](https://make.fun/bounty/predicted-perps-week-01)

Strategy: BTC/ETH perps paper only, tiny notional far below 20% cap, risk<=0.5% per trade, net exposure capped, no CPI/FOMC extremes, daily -2% total -5% stop, >=10 fills, MPPM steady.

`main.py` copies `PREDICTED.json` to `/output/PREDICTED.json`.
`run_live.py` is the paper runner (dry-run unless `PREDICTED_LIVE=1`);
API keys come from the environment and are never committed.
