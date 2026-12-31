# 10-trade fixture, worked by hand

Six sessions, 2024-03-04 to 2024-03-11. MES: $5 per point, tick 0.25, so one tick is $1.25 per contract.
Commission is $0.62 per contract per side. Inputs are in `fixture_run/`.

## Decisions

| Question | Choice | Why |
|---|---|---|
| R divides pnl by: planned risk, or `risk_dollars`? | Planned risk | It is the amount actually risked on the trade |
| Do sessions with no trade count as 0 in daily Sharpe? | Yes, count as 0 | sqrt(252) assumes a result for every trading day |

## Per trade

- planned risk = contracts x |signal_close - stop| x 5
- commission = 2 x 0.62 x contracts
- slippage = 1.25 x contracts x (1 if the exit is a target, otherwise 2)
- gross = pnl + commission + slippage

### Inputs, copied from setups.csv and trades.csv

| setup | session | contracts | signal_close | stop | exit | pnl |
|---|---|---|---|---|---|---|
| 0 | 2024-03-04 | 6 | 5130.00 | 5124.00 | stop | -202.44 |
| 2 | 2024-03-04 | 8 | 5126.00 | 5131.00 | target | 270.08 |
| 3 | 2024-03-05 | 5 | 5098.00 | 5105.00 | target | 250.05 |
| 4 | 2024-03-06 | 10 | 5112.00 | 5108.00 | stop | -237.40 |
| 5 | 2024-03-06 | 13 | 5108.50 | 5105.50 | stop | -259.87 |
| 6 | 2024-03-06 | 5 | 5104.00 | 5112.00 | target | 287.55 |
| 9 | 2024-03-08 | 6 | 5170.00 | 5164.00 | stop | -202.44 |
| 10 | 2024-03-08 | 8 | 5160.00 | 5155.00 | session | -9.92 |
| 11 | 2024-03-11 | 16 | 5115.00 | 5117.50 | stop | -259.84 |
| 12 | 2024-03-11 | 5 | 5118.00 | 5111.00 | target | 250.05 |

### Your calculations

| setup | planned risk | R | commission | slippage | gross | running $ | running R |
|---|---|---|---|---|---|---|---|
| 0 | 180.00 | -1.1247 | 7.44 | 15.00 | -180.00 | -202.44 | -1.1247 |
| 2 | 200.00 | 1.3504  | 9.92 | 10.00 | 290.00  | 67.64   | 0.2257  |
| 3 | 175.00 | 1.4289  | 6.2  | 6.25  | 262.50  | 317.69  | 1.6546  |
| 4 | 200.00 | -1.1870 | 12.40 | 25.00 | -200.00 | 80.29 | 0.4676 |
| 5 | 195.00 | -1.3327 | 16.12 | 32.50 | -211.25 | -179.58 | -0.8651 |
| 6 | 200.00 | 1.4378 | 6.20 | 6.25 | 300.00 | 107.97 | 0.5727 |
| 9 | 180.00 | -1.1247 | 7.44 | 15.00 | -180.00 | -94.47 | -0.5520 |
| 10 | 200.00 | -0.0496 | 9.92 | 20.00 | 20.00 | -104.39 | -0.6016 |
| 11 | 200.00 | -1.2992 | 19.84 | 40.00 | -200.00 | -364.23 | -1.9008 |
| 12 | 175.00 | 1.4289 | 6.20 | 6.25 | 262.50 | -114.18 | -0.4719 |

## Per session

| session | R that day |
|---|---|
| 2024-03-04 | 0.2257  |
| 2024-03-05 | 1.4289  |
| 2024-03-06 | -1.0819 |
| 2024-03-07 | 0       |
| 2024-03-08 | -1.1743 |
| 2024-03-11 | 0.1297  |

## Summary

| Metric | Formula | Answer |
|---|---|---|
| Win rate | trades with pnl > 0 / trades | 0.4000 |
| Expectancy, after everything | mean of pnl in R | -0.0472 |
| Expectancy, after slippage only | mean of (gross - slippage) in R | 0.0056 |
| Expectancy, before costs | mean of gross in R | 0.0967 |
| Profit factor | sum of winning $ / size of the sum of losing $ | 0.9026 |
| Max drawdown, $ | largest drop from a running peak, starting the account at 0 | 681.92 |
| Max drawdown, R | same, on running R | 3.5554 |
| Daily Sharpe, annualized | mean daily R / sample std (n - 1) x sqrt(252) | -1.2987 |
