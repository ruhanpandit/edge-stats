# 10-trade fixture, worked by hand

Six sessions, 2024-03-04 to 2024-03-11. MES: $5 per point, tick 0.25, so one tick is $1.25 per contract.
Commission is $0.62 per contract per side. Inputs are in `fixture_run/`.

## Decisions

| Question | Choice | Why |
|---|---|---|
| R divides pnl by: planned risk, or `risk_dollars`? | Planned risk | It is the amount actually risked on the trade |
| Do sessions with no trade count as 0 in daily Sharpe? | | |

## Per trade

- planned risk = contracts x |signal_close - stop| x 5
- commission = 2 x 0.62 x contracts
- slippage = 1.25 x contracts x (1 if the exit is a target, otherwise 2)
- gross = pnl + commission + slippage

`signal_close` is in setups.csv. Match rows on the `setup` column.

| setup | planned risk | pnl | R | commission | slippage | gross | running $ | running R |
|---|---|---|---|---|---|---|---|---|
| 0 | 180.00 | -202.44 | -1.1247 | 7.44 | 15.00 | -180.00 | -202.44 | -1.1247 |
| 2 | | 270.08 | | | | | | |
| 3 | | 250.05 | | | | | | |
| 4 | | -237.40 | | | | | | |
| 5 | | -259.87 | | | | | | |
| 6 | | 287.55 | | | | | | |
| 9 | | -202.44 | | | | | | |
| 10 | | -9.92 | | | | | | |
| 11 | | -259.84 | | | | | | |
| 12 | | 250.05 | | | | | | |

## Per session

| session | R that day |
|---|---|
| 2024-03-04 | |
| 2024-03-05 | |
| 2024-03-06 | |
| 2024-03-07 | |
| 2024-03-08 | |
| 2024-03-11 | |

## Summary

| Metric | Formula | Answer |
|---|---|---|
| Win rate | trades with pnl > 0 / trades | |
| Expectancy, after everything | mean of pnl in R | |
| Expectancy, after slippage only | mean of (gross - slippage) in R | |
| Expectancy, before costs | mean of gross in R | |
| Profit factor | sum of winning $ / size of the sum of losing $ | |
| Max drawdown, $ | largest drop from a running peak, starting the account at 0 | |
| Max drawdown, R | same, on running R | |
| Daily Sharpe, annualized | mean daily R / sample std (n - 1) x sqrt(252) | |
