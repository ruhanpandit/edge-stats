"""Performance metrics. R is pnl divided by planned dollar risk."""

from collections.abc import Sequence

import numpy as np
import pandas as pd

SESSIONS_PER_YEAR = 252


def planned_risk(trades: pd.DataFrame, dollars_per_point: float) -> pd.Series:
    """Dollars at risk per trade: contracts x |signal_close - stop| x dollars per point."""
    return trades["contracts"] * dollars_per_point * abs(trades["signal_close"] - trades["stop"])


def win_rate(pnl: pd.Series) -> float:
    """Share of trades with pnl above 0."""
    trades_won = 0
    for curr in pnl:
        if curr > 0:
            trades_won += 1
    return trades_won / len(pnl)


def expectancy(r: pd.Series) -> float:
    """Average R per trade."""
    return sum(r) / len(r)


def profit_factor(pnl: pd.Series) -> float:
    """Total won divided by total lost. Infinity when nothing was lost."""
    won = 0
    lost = 0
    for curr in pnl:
        if curr > 0:
            won += curr
        elif curr < 0:
            lost -= curr

    if lost == 0:
        return float('inf')
    return won / lost


def max_drawdown(values: pd.Series) -> float:
    """Largest fall of the running total from its peak so far, as a positive number.

    The running total starts at 0, so a losing first trade is already a drawdown.
    """
    total = 0.0
    peak = 0.0
    worst = 0.0
    for curr in values:
        total += curr
        peak = max(peak, total)
        worst = max(worst, peak - total)
    return worst


def daily_totals(
    values: pd.Series, session_date: pd.Series, sessions: Sequence[int]
) -> pd.Series:
    """Sum per session, in the order of sessions, with 0 where there was no trade.

    Raises ValueError if a trade's session is not in sessions.
    """
    days = {day : 0.0 for day in sessions}
    for day, value in zip(session_date, values):
        if day not in days:
            raise ValueError(f"trade on {day}, which is not in sessions")
        days[day] += value
    return pd.Series(days)


def sharpe(daily: pd.Series) -> float:
    """Mean / sample standard deviation (n - 1) x sqrt(252)."""
    return float(daily.mean() / daily.std() * np.sqrt(SESSIONS_PER_YEAR))
