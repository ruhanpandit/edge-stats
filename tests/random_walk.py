"""One-minute bars from a random walk, where no entry rule can have an edge."""

import numpy as np
import pandas as pd
from futures_data_store.query import to_arrays

MINUTES = 180  # 09:00 to 11:59 ET


def random_walk_bars(n_days: int, seed: int) -> dict[str, np.ndarray]:
    rng = np.random.default_rng(seed)
    ts = np.concatenate([
        pd.date_range(day + pd.Timedelta(hours=9), periods=MINUTES, freq="min",
                      tz="America/New_York").tz_convert("UTC").tz_localize(None).to_numpy()
        for day in pd.bdate_range("2023-01-02", periods=n_days)
    ])
    path = rng.normal(0, 0.55, size=(len(ts), 12)).cumsum(axis=1)
    start = 4500 + np.concatenate([[0], path[:-1, -1].cumsum()])
    prices = np.round(np.column_stack([start, start[:, None] + path]) / 0.25) * 0.25
    return to_arrays(pd.DataFrame({
        "ts": ts,
        "open": prices[:, 0],
        "high": prices.max(axis=1),
        "low": prices.min(axis=1),
        "close": prices[:, -1],
        "volume": np.ones(len(ts), dtype=np.uint64),
        "instrument_id": np.ones(len(ts), dtype=np.uint32),
    }))
