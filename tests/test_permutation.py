import os
from dataclasses import replace

import numpy as np
import pandas as pd
import pytest
from futures_data_store.query import get_bars, to_arrays
from fvg_signal_lab.run import run_on_bars
from random_walk import MINUTES, random_walk_bars

from edge_stats.metrics import planned_risk
from edge_stats.permutation import (
    p_value,
    permutation_test,
    prepare_entries,
    random_bars,
    simulate,
)


def assert_real_candles_give_the_real_trades(bars, config):
    """With nothing moved, the random-entry code must reproduce fvg-signal-lab's trades."""
    result = run_on_bars(bars, config)
    trades = result.trades.join(result.setups["signal_close"])
    entries = prepare_entries(bars, result.setups, config)
    r = simulate(bars, entries, entries.signal_bar, config)
    assert len(r) > 10
    np.testing.assert_allclose(r, trades["pnl"] / planned_risk(trades, 5.0))


@pytest.mark.parametrize("max_trades", [1, 3])
def test_real_candles_give_the_real_trades(run, max_trades):
    config = replace(run.config, max_trades_per_day=max_trades)
    assert_real_candles_give_the_real_trades(random_walk_bars(30, seed=1), config)


@pytest.mark.skipif(not os.environ.get("EDGE_LAB_DATA_DIR"), reason="EDGE_LAB_DATA_DIR is not set")
def test_real_candles_give_the_real_trades_on_market_data(run):
    bars = to_arrays(get_bars("ES", "2024-03-01", "2024-03-28", session="globex"))
    assert_real_candles_give_the_real_trades(bars, run.config)


def test_last_bar_is_the_end_of_the_window(run):
    bars = random_walk_bars(5, seed=1)
    entries = prepare_entries(bars, run_on_bars(bars, run.config).setups, run.config)
    et = pd.to_datetime(bars["ts_ns"][entries.last_bar], utc=True).tz_convert("America/New_York")
    assert set(et.strftime("%H:%M")) == {"10:59"}
    assert (entries.signal_bar <= entries.last_bar).all()


def test_random_bars_reach_both_ends_and_go_no_further():
    signal, last = np.full(500, 10), np.full(500, 13)
    bars = random_bars(signal, last, np.random.default_rng(1))
    assert bars.dtype == np.int64
    assert set(bars.tolist()) == {10, 11, 12, 13}


def test_random_bars_use_each_setups_own_range():
    bars = random_bars(np.array([5, 100]), np.array([5, 101]), np.random.default_rng(1))
    assert bars[0] == 5
    assert bars[1] in (100, 101)


def test_p_value():
    assert p_value(0.5, np.array([0.1, 0.2, 0.6])) == 0.5  # (1 + 1) / (1 + 3)


def test_p_value_counts_ties_and_is_never_zero():
    assert p_value(0.5, np.array([0.5, 0.1, 0.1])) == 0.5
    assert p_value(9.0, np.zeros(99)) == 0.01


def test_same_seed_gives_the_same_result(run):
    bars = random_walk_bars(20, seed=1)
    setups = run_on_bars(bars, run.config).setups
    first, again, other = (
        permutation_test(bars, setups, run.config, seed=s, n_runs=50) for s in (1, 1, 2)
    )
    assert first.random.shape == (50,)
    assert len(set(first.random.tolist())) > 1  # the runs must differ from each other
    assert first.p_value == again.p_value and (first.random == again.random).all()
    assert (first.random != other.random).any()


def test_finds_a_signal_that_really_can_time_entries(run):
    """A cheating signal that knows the next 15 minutes must beat every random run."""
    bars = random_walk_bars(60, seed=1)
    signal = np.arange(60) * MINUTES + 45
    close = bars["close"]
    side = np.where(close[signal + 15] >= close[signal], 1, -1)
    setups = pd.DataFrame({
        "signal_candle_et": pd.to_datetime(bars["ts_ns"][signal], utc=True),
        "side": np.where(side == 1, "buy", "sell"),
        "signal_close": close[signal],
        "stop": close[signal] - side * 4.0,
        "contracts": 10,
    })
    assert permutation_test(bars, setups, run.config, seed=1, n_runs=99).p_value == 0.01


def test_no_false_alarms_on_a_random_walk(run):
    """With no edge, p-values average 0.5. Letting entries move earlier gives about 0.77."""
    config = replace(run.config, max_trades_per_day=1)
    p = []
    for seed in range(100):
        bars = random_walk_bars(60, seed)
        setups = run_on_bars(bars, config).setups
        p.append(permutation_test(bars, setups, config, seed=seed, n_runs=99).p_value)
    assert 0.4 < np.mean(p) < 0.6
