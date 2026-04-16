from __future__ import annotations

import pandas as pd

from .base import Strategy
from ..features.indicators import atr


class BreakoutStrategy(Strategy):
    name = "breakout"

    def __init__(self, lookback: int = 30, atr_window: int = 14,
                 stop_max: float = 0.02, takeprofit_max: float = 0.05):
        self.lookback = lookback
        self.atr_window = atr_window
        self.stop_max = stop_max
        self.takeprofit_max = takeprofit_max

    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        highs = df['high'].rolling(self.lookback, min_periods=self.lookback).max().shift(1)
        lows = df['low'].rolling(self.lookback, min_periods=self.lookback).min().shift(1)
        a = atr(df['high'], df['low'], df['close'], self.atr_window)

        signal = pd.Series(0, index=df.index, dtype=int)
        long_cond = df['close'] > highs
        short_cond = df['close'] < lows
        signal[long_cond] = 1
        signal[short_cond] = -1

        # confidence based on distance from breakout level scaled by ATR
        conf = ((df['close'] - highs).abs() / a).clip(0, 3) / 3
        conf = conf.fillna(0.0)

        rationale = pd.Series("", index=df.index, dtype=str)
        rationale[long_cond] = f"Close broke above {self.lookback}-bar high"
        rationale[short_cond] = f"Close broke below {self.lookback}-bar low"

        out = pd.DataFrame({
            'signal': signal,
            'confidence': conf,
            'rationale': rationale,
            'stop': self.stop_max,
            'takeprofit': self.takeprofit_max,
        }, index=df.index)
        return out
