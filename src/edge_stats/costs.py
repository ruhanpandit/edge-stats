"""Split each trade's pnl into gross profit, slippage and commission."""

import numpy as np
import pandas as pd
from fvg_signal_lab.config import TICK_SIZE


def cost_breakdown(
    trades: pd.DataFrame, commission_per_side: float, dollars_per_point: float
) -> pd.DataFrame:
    """Return commission, slippage and gross in dollars, one row per trade.

    Entries pay 1 tick. Every exit except a target pays 1 more.
    gross = pnl + commission + slippage
    """
    commission = 2 * commission_per_side * trades["contracts"]
    ticks = np.where(trades["exit_reason"] == "target", 1, 2)
    slippage = ticks * TICK_SIZE * dollars_per_point * trades["contracts"]
    gross = trades["pnl"] + commission + slippage

    return pd.DataFrame({
        "commission": commission,
        "slippage": slippage,
        "gross": gross,
    })
