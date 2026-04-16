from __future__ import annotations

import pandas as pd

from .base import Strategy
from ..features.indicators import ema, rsi


class MomentumStrategy(Strategy):
    name = "momentum"

    def __init__(self, fast: int = 12, slow: int = 26, rsi_window: int = 14,
                 rsi_floor: float = 45, rsi_ceiling: float = 55,
                 stop_max: float = 0.02, takeprofit_max: float = 0.05):
        self.fast = fast
        self.slow = slow
        self.rsi_window = rsi_window
        self.rsi_floor = rsi_floor
        self.rsi_ceiling = rsi_ceiling
        self.stop_max = stop_max
        self.takeprofit_max = takeprofit_max

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        efast = ema(df['close'], self.fast)
        eslow = ema(df['close'], self.slow)
        r = rsi(df['close'], self.rsi_window)

        signal = pd.Series(0, index=df.index, dtype=int)
        long_cond = (efast > eslow) & (r > self.rsi_ceiling)
        short_cond = (efast < eslow) & (r < self.rsi_floor)
        signal[long_cond] = 1
        signal[short_cond] = -1

        # confidence based on EMA spread
        spread = ((efast - eslow) / df['close']).abs().clip(0, 0.01) / 0.01
        conf = spread.fillna(0.0)

        rationale = pd.Series("", index=df.index, dtype=str)
        rationale[long_cond] = "Fast EMA above slow EMA and RSI strong"
        rationale[short_cond] = "Fast EMA below slow EMA and RSI weak"

        out = pd.DataFrame({
            'signal': signal,
            'confidence': conf,
            'rationale': rationale,
            'stop': self.stop_max,
            'takeprofit': self.takeprofit_max,
        }, index=df.index)
        return out
