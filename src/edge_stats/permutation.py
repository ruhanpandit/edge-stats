"""Does the signal enter at better moments than random ones later the same morning?"""

from dataclasses import dataclass

import numpy as np
import pandas as pd
from backtest_engine import run_engine
from fvg_signal_lab.config import CONTRACTS, TICK_SIZE, StrategyConfig
from fvg_signal_lab.orders import snap
from fvg_signal_lab.position import KEPT, position_status


@dataclass(frozen=True)
class Entries:
    """What a random twin keeps from its real setup, one element per setup."""

    side: np.ndarray         # 1 buy, -1 sell
    stop_points: np.ndarray  # distance from signal close to stop
    contracts: np.ndarray
    signal_bar: np.ndarray   # the real signal candle
    last_bar: np.ndarray     # the last candle of that session's entry window


@dataclass(frozen=True)
class PermutationResult:
    real: float         # expectancy of the real entries, in R after costs
    random: np.ndarray  # expectancy of each random run
    p_value: float


def prepare_entries(
    bars: dict[str, np.ndarray], setups: pd.DataFrame, config: StrategyConfig
) -> Entries:
    """Find each setup's signal candle and the last candle it could move to."""
    setups = setups[setups["contracts"] > 0]
    opens = pd.DatetimeIndex(pd.to_datetime(setups["signal_candle_et"], utc=True))
    signal_ns = opens.tz_localize(None).to_numpy().astype("datetime64[ns]").astype(np.int64)
    signal_bar = np.searchsorted(bars["ts_ns"], signal_ns)
    if (signal_bar == len(bars["ts_ns"])).any() or (bars["ts_ns"][signal_bar] != signal_ns).any():
        raise ValueError("a setup's signal candle is not in the price data")

    et = pd.to_datetime(bars["ts_ns"], utc=True).tz_convert("America/New_York")
    minute = np.asarray(et.hour * 60 + et.minute)
    start, end = (int(t[:2]) * 60 + int(t[3:]) for t in (config.window_start, config.window_end))
    window = np.flatnonzero((minute >= start) & (minute < end))
    last_bar = pd.Series(window).groupby(bars["session_date"][window]).max()

    return Entries(
        side=np.where(setups["side"] == "buy", 1, -1).astype(np.int32),
        stop_points=(setups["signal_close"] - setups["stop"]).abs().to_numpy(),
        contracts=setups["contracts"].to_numpy(np.int32),
        signal_bar=signal_bar.astype(np.int64),
        last_bar=last_bar.loc[bars["session_date"][signal_bar]].to_numpy(np.int64),
    )


def simulate(
    bars: dict[str, np.ndarray], entries: Entries, bar: np.ndarray, config: StrategyConfig
) -> np.ndarray:
    """Signal each setup on the given candle instead. Returns R for the trades that are kept."""
    close = bars["close"][bar]
    side, points = entries.side, entries.stop_points
    dollars_per_point = CONTRACTS[config.contract].dollars_per_point
    trades = run_engine(
        bars["open"], bars["high"], bars["low"], bars["close"],
        bars["session_date"], bars["instrument_id"],
        bar, side,
        np.zeros(len(bar), dtype=np.int32),  # market orders
        np.zeros(len(bar)),                  # entry_price is unused for market orders
        close - side * points,
        snap(close + side * config.target_r * points, side),
        entries.contracts,
        TICK_SIZE, dollars_per_point, config.commission_per_side,
    )
    status = position_status(trades, bars["session_date"], config.max_trades_per_day)
    kept = trades[status == KEPT]
    setup = kept["order_index"]
    return kept["pnl"] / (entries.contracts[setup] * points[setup] * dollars_per_point)


def random_bars(
    signal_bar: np.ndarray, last_bar: np.ndarray, rng: np.random.Generator
) -> np.ndarray:
    """Pick one candle per setup, from its signal candle to its last candle, both included.

    Never earlier: the side is only known at the signal, so an earlier entry would use
    a move that had not happened yet.
    """
    return rng.integers(signal_bar, last_bar + 1)


def p_value(real: float, random: np.ndarray) -> float:
    """(1 + random runs at least as good as the real one) / (1 + random runs)."""
    at_least_as_good = (random >= real).sum()
    return float((1 + at_least_as_good) / (1 + len(random)))


def permutation_test(
    bars: dict[str, np.ndarray],
    setups: pd.DataFrame,
    config: StrategyConfig,
    *,
    seed: int,
    n_runs: int = 1000,
) -> PermutationResult:
    """Compare the real entries' expectancy with n_runs runs of random entries."""
    entries = prepare_entries(bars, setups, config)
    rng = np.random.default_rng(seed)
    real = float(simulate(bars, entries, entries.signal_bar, config).mean())

    random = []
    for _ in range(n_runs):
        bar = random_bars(entries.signal_bar, entries.last_bar, rng)
        r = simulate(bars, entries, bar, config)
        random.append(r.mean())
    random = np.array(random)
    return PermutationResult(real, random, p_value(real, random))

