import numpy as np
import pandas as pd
import pytest

from edge_stats.bootstrap import bootstrap_ci, day_sums_and_counts, resampled_means


def test_day_sums_and_counts():
    values = pd.Series([1.0, -1.5, 2.0, 3.0])
    days = pd.Series([20240304, 20240304, 20240305, 20240306])
    sums, counts = day_sums_and_counts(values, days)
    assert sums.tolist() == [-0.5, 2.0, 3.0]
    assert counts.tolist() == [2, 1, 1]


def test_one_mean_per_resample_and_the_seed_decides_them():
    sums, counts = np.array([1.5, -1.0, 0.5]), np.array([1, 1, 2])
    first = resampled_means(sums, counts, 200, seed=1)
    assert first.shape == (200,)
    assert (first == resampled_means(sums, counts, 200, seed=1)).all()
    assert (first != resampled_means(sums, counts, 200, seed=2)).any()


def test_days_stay_whole():
    """Every day is +1 and -1, so any set of whole days averages 0. Single trades would not."""
    values = pd.Series([1.0, -1.0] * 20)
    days = pd.Series(np.repeat(np.arange(20), 2))
    assert bootstrap_ci(values, days, seed=1, n_resamples=500) == (0.0, 0.0)


def test_busy_days_count_once_per_trade():
    """One trade of 1 on day A, three trades of 0 on day B.

    Drawing AA gives 1, BB gives 0 and AB gives 1/4. Averaging day averages would give 1/2.
    """
    means = resampled_means(np.array([1.0, 0.0]), np.array([1, 3]), 200, seed=1)
    assert set(means.tolist()) == {0.0, 0.25, 1.0}


def test_matches_the_formula_when_there_is_one_trade_per_day():
    r = pd.Series(np.random.default_rng(5).choice([1.5, -1.0], size=1000))
    low, high = bootstrap_ci(r, pd.Series(range(1000)), seed=1)
    standard_error = r.std() / np.sqrt(len(r))
    assert low == pytest.approx(r.mean() - 1.96 * standard_error, abs=0.005)
    assert high == pytest.approx(r.mean() + 1.96 * standard_error, abs=0.005)


def test_a_higher_level_gives_a_wider_interval():
    r = pd.Series(np.random.default_rng(5).choice([1.5, -1.0], size=200))
    days = pd.Series(range(200))
    low_80, high_80 = bootstrap_ci(r, days, seed=1, level=0.80)
    low_95, high_95 = bootstrap_ci(r, days, seed=1, level=0.95)
    assert low_95 < low_80 < high_80 < high_95


def test_works_for_win_rate(run):
    won = run.trades["pnl"] > 0
    low, high = bootstrap_ci(won, run.trades["session_date"], seed=1)
    assert 0 <= low < 0.4 < high <= 1
