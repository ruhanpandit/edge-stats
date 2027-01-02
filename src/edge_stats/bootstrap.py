"""Confidence intervals from resampling whole trading days."""

import numpy as np
import pandas as pd


def day_sums_and_counts(
    values: pd.Series, session_date: pd.Series
) -> tuple[np.ndarray, np.ndarray]:
    """Return each day's total and its number of trades, one entry per day traded."""
    sums = {}
    counts = {}
    for day, value in zip(session_date, values):
        sums[day] = sums.get(day, 0) + value
        counts[day] = counts.get(day, 0) + 1
    return np.array(list(sums.values())), np.array(list(counts.values()))


def resampled_means(
    sums: np.ndarray, counts: np.ndarray, n_resamples: int, seed: int
) -> np.ndarray:
    """Draw as many days as there are, with replacement, n_resamples times.

    Returns the average per trade of each draw: total of its days / trades in its days.
    """
    rng = np.random.default_rng(seed)
    res = []
    for _ in range(n_resamples):
        picks = rng.integers(0, len(sums), size=len(sums))
        average = sums[picks].sum() / counts[picks].sum()
        res.append(average)
    return np.array(res)


def bootstrap_ci(
    values: pd.Series,
    session_date: pd.Series,
    *,
    seed: int,
    n_resamples: int = 10_000,
    level: float = 0.95,
) -> tuple[float, float]:
    """Return the low and high end of the interval for the average of values.

    Pass R for expectancy, or pnl > 0 for win rate, which is an average of 0s and 1s.
    """
    sums, counts = day_sums_and_counts(values, session_date)
    averages = resampled_means(sums, counts, n_resamples, seed)

    tail = (1 - level) / 2
    low = np.quantile(averages, tail)
    high = np.quantile(averages, 1 - tail)
    return float(low), float(high)