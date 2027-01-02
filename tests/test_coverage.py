"""Does a 95% interval contain the true expectancy about 95% of the time?"""

from synthetic import coverage


def test_coverage_with_about_1000_trades():
    assert 0.93 <= coverage(n_sets=1000, n_days=500, n_resamples=1000, seed=1) <= 0.97
