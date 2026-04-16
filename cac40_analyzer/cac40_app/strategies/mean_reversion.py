from __future__ import annotations

import pandas as pd

from .base import Strategy
from ..features.indicators import zscore


class MeanReversionStrategy(Strategy):
    name = "mean_reversion"

    def __init__(self, window: int = 60, entry_z: float = 2.0, exit_z: float = 0.5,
                 stop_max: float = 0.02, takeprofit_max: float = 0.05):
        self.window = window
        self.entry_z = entry_z
        self.exit_z = exit_z
        self.stop_max = stop_max
        self.takeprofit_max = takeprofit_max

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        z = zscore(df['close'], self.window)
        signal = pd.Series(0, index=df.index, dtype=int)
        # contrarian: if price is high vs mean -> short; low -> long
        long_cond = z < -self.entry_z
        short_cond = z > self.entry_z
        signal[long_cond] = 1
        signal[short_cond] = -1

        conf = (z.abs() / (self.entry_z * 2)).clip(0, 1).fillna(0.0)

        rationale = pd.Series("", index=df.index, dtype=str)
        rationale[long_cond] = f"Z-score {z[long_cond].round(2).astype(str)} below -{self.entry_z}"
        rationale[short_cond] = f"Z-score {z[short_cond].round(2).astype(str)} above {self.entry_z}"

        out = pd.DataFrame({
            'signal': signal,
            'confidence': conf,
            'rationale': rationale,
            'stop': self.stop_max,
            'takeprofit': self.takeprofit_max,
        }, index=df.index)
        return out
