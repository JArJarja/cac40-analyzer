from __future__ import annotations

import abc
from dataclasses import dataclass
from typing import Dict, Any

import pandas as pd


@dataclass
class Signal:
    timestamp: pd.Timestamp
    direction: int  # -1 short, +1 long, 0 neutral
    confidence: float
    rationale: str
    stop_suggested: float  # in fractional return, e.g. 0.02
    takeprofit_suggested: float  # in fractional return, e.g. 0.05


class Strategy(abc.ABC):
    name: str

    @abc.abstractmethod
    def generate_signals(self, df: pd.DataFrame) -> pd.DataFrame:
        """Return a dataframe aligned to df.index with columns:
        - signal (-1,0,+1)
        - confidence (0..1)
        - rationale (string)
        - stop (fractional)
        - takeprofit (fractional)
        """
        raise NotImplementedError

    def params(self) -> Dict[str, Any]:
        return {}
