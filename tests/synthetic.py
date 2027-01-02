"""Made-up trades whose true expectancy is known exactly."""

import numpy as np
import pandas as pd

from edge_stats.bootstrap import bootstrap_ci

WIN_CHANCE = 0.45
TRUE_EXPECTANCY = WIN_CHANCE * 1.5 - (1 - WIN_CHANCE) * 1.0  # 0.125R; the noise averages 0


def synthetic_trades(n_days: int, rng: np.random.Generator) -> tuple[pd.Series, pd.Series]:
    """1 to 3 trades a day, so about 2 x n_days in all. Returns R and session_date.

    Each trade wins 1.5R or loses 1R, plus its own noise and noise shared by its whole day.
    """
    days = np.repeat(np.arange(n_days), rng.integers(1, 4, size=n_days))
    r = np.where(rng.random(len(days)) < WIN_CHANCE, 1.5, -1.0)
    r += rng.normal(0, 0.1, size=len(days))
    r += rng.normal(0, 0.5, size=n_days)[days]
    return pd.Series(r), pd.Series(days)


def coverage(n_sets: int, n_days: int, n_resamples: int, seed: int) -> float:
    """Share of trade sets whose 95% interval contains the true expectancy."""
    hits = 0
    for k in range(n_sets):
        r, days = synthetic_trades(n_days, np.random.default_rng([seed, k]))
        low, high = bootstrap_ci(r, days, seed=k, n_resamples=n_resamples)
        hits += low <= TRUE_EXPECTANCY <= high
    return hits / n_sets


if __name__ == "__main__":
    for n_days in (5, 50, 500):
        share = coverage(n_sets=1000, n_days=n_days, n_resamples=1000, seed=1)
        print(f"about {2 * n_days:>4} trades: {share:.1%} of intervals contain the true value")
