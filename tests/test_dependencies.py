"""Pin the parts of the earlier packages that this repo relies on."""

from importlib.metadata import version

from backtest_engine import ExitReason
from fvg_signal_lab.config import CONTRACTS, TICK_SIZE


def test_pinned_versions():
    assert version("fvg-signal-lab") == "0.1.0"
    assert version("backtest-engine-cpp") == "0.2.0"
    assert version("futures-data-store") == "0.2.1"


def test_tick_value_inputs():
    assert TICK_SIZE == 0.25
    assert CONTRACTS["MES"].dollars_per_point == 5.0
    assert CONTRACTS["MNQ"].dollars_per_point == 2.0


def test_exit_reasons():
    """Slippage depends on whether the exit was a target, so a new reason must fail here."""
    assert {r.name for r in ExitReason} == {"TARGET", "STOP", "SESSION", "ROLL", "END_OF_DATA"}
