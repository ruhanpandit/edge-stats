"""Expected values come from tests/data/fixture_by_hand.md, rounded as written there."""

import math

import pandas as pd
import pytest

from edge_stats.metrics import (
    daily_totals,
    expectancy,
    max_drawdown,
    planned_risk,
    profit_factor,
    sharpe,
    win_rate,
)

SESSIONS = [20240304, 20240305, 20240306, 20240307, 20240308, 20240311]


def to_4(value):
    return pytest.approx(value, abs=0.000051)


@pytest.fixture
def pnl(run):
    return run.trades["pnl"]


@pytest.fixture
def r(run, pnl):
    return pnl / planned_risk(run.trades, run.dollars_per_point)


def test_planned_risk(run):
    risk = planned_risk(run.trades, run.dollars_per_point)
    assert risk.tolist() == [180, 200, 175, 200, 195, 200, 180, 200, 200, 175]


def test_r_per_trade(r):
    assert r.tolist() == to_4(
        [-1.1247, 1.3504, 1.4289, -1.1870, -1.3327, 1.4378, -1.1247, -0.0496, -1.2992, 1.4289]
    )


def test_win_rate(pnl):
    assert win_rate(pnl) == 0.4


def test_break_even_trade_is_not_a_win():
    assert win_rate(pd.Series([10.0, 0.0])) == 0.5


def test_expectancy(r):
    assert expectancy(r) == to_4(-0.0472)


def test_profit_factor(pnl):
    assert profit_factor(pnl) == to_4(0.9026)


def test_profit_factor_without_losses_is_infinite():
    assert profit_factor(pd.Series([10.0, 5.0])) == math.inf


def test_max_drawdown(pnl, r):
    assert max_drawdown(pnl) == pytest.approx(681.92)
    assert max_drawdown(r) == to_4(3.5554)


def test_drawdown_counts_from_a_starting_balance_of_zero():
    assert max_drawdown(pd.Series([-3.0, 1.0])) == 3.0


def test_no_drawdown_when_every_trade_wins():
    assert max_drawdown(pd.Series([1.0, 2.0])) == 0.0


def test_daily_totals(run, r):
    daily = daily_totals(r, run.trades["session_date"], SESSIONS)
    assert daily.index.tolist() == SESSIONS
    assert daily.tolist() == to_4([0.2257, 1.4289, -1.0819, 0, -1.1743, 0.1297])
    assert daily.sum() == pytest.approx(r.sum())


def test_daily_totals_rejects_a_trade_outside_the_sessions(run, r):
    with pytest.raises(ValueError):
        daily_totals(r, run.trades["session_date"], SESSIONS[:-1])


def test_sharpe(run, r):
    assert sharpe(daily_totals(r, run.trades["session_date"], SESSIONS)) == to_4(-1.2987)
