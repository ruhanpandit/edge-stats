"""Read a run folder written by fvg-lab run."""

from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from fvg_signal_lab.config import CONTRACTS, StrategyConfig, load_config


@dataclass(frozen=True)
class RunFolder:
    config: StrategyConfig
    trades: pd.DataFrame  # trades.csv plus signal_close, indexed by setup
    setups: pd.DataFrame  # every setup, traded or not

    @property
    def dollars_per_point(self) -> float:
        return CONTRACTS[self.config.contract].dollars_per_point


def load_run(folder: str | Path) -> RunFolder:
    folder = Path(folder)
    trades = pd.read_csv(folder / "trades.csv", index_col="setup")
    setups = pd.read_csv(folder / "setups.csv", index_col="setup")
    # Joins on the setup number, because setups.csv also has rows that never traded.
    trades = trades.join(setups["signal_close"], validate="one_to_one")
    if trades["signal_close"].isna().any():
        raise ValueError(f"{folder}: trades.csv has a setup that is not in setups.csv")
    return RunFolder(load_config(folder / "config.yaml"), trades, setups)
