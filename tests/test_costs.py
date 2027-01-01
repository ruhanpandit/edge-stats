"""Expected values come from tests/data/fixture_by_hand.md."""

import pytest

from edge_stats.costs import cost_breakdown
from edge_stats.metrics import expectancy, planned_risk


@pytest.fixture
def costs(run):
    return cost_breakdown(run.trades, run.config.commission_per_side, run.dollars_per_point)


def test_commission(costs):
    assert costs["commission"].tolist() == pytest.approx(
        [7.44, 9.92, 6.20, 12.40, 16.12, 6.20, 7.44, 9.92, 19.84, 6.20]
    )


def test_slippage(costs):
    assert costs["slippage"].tolist() == pytest.approx(
        [15.00, 10.00, 6.25, 25.00, 32.50, 6.25, 15.00, 20.00, 40.00, 6.25]
    )


def test_gross(costs):
    assert costs["gross"].tolist() == pytest.approx(
        [-180.00, 290.00, 262.50, -200.00, -211.25, 300.00, -180.00, 20.00, -200.00, 262.50]
    )


def test_expectancy_at_each_cost_level(run, costs):
    risk = planned_risk(run.trades, run.dollars_per_point)
    before_costs = expectancy(costs["gross"] / risk)
    after_slippage = expectancy((costs["gross"] - costs["slippage"]) / risk)
    after_everything = expectancy(run.trades["pnl"] / risk)

    assert before_costs == pytest.approx(0.0967, abs=0.000051)
    assert after_slippage == pytest.approx(0.0056, abs=0.000051)
    assert after_everything == pytest.approx(-0.0472, abs=0.000051)
