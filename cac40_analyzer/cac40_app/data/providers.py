from __future__ import annotations

import abc
from dataclasses import dataclass
from typing import Optional

import pandas as pd


@dataclass
class MarketData:
    df: pd.DataFrame  # index: datetime (tz-aware). columns: open, high, low, close, volume
    symbol: str
    interval: str


class MarketDataProvider(abc.ABC):
    @abc.abstractmethod
    def load(self, symbol: str, interval: str = "1min") -> MarketData:
        raise NotImplementedError


class CSVProvider(MarketDataProvider):
    def __init__(self, path: str, timezone: str = "Europe/Paris"):
        self.path = path
        self.timezone = timezone

    def load(self, symbol: str, interval: str = "1min") -> MarketData:
        df = pd.read_csv(self.path)
        if 'timestamp' not in df.columns:
            raise ValueError("CSV must contain a 'timestamp' column")
        df['timestamp'] = pd.to_datetime(df['timestamp'], utc=True, errors='coerce')
        if df['timestamp'].isna().any():
            raise ValueError("Invalid timestamps found in CSV")
        df = df.set_index('timestamp').sort_index()
        # convert to configured timezone
        df.index = df.index.tz_convert(self.timezone)
        needed = {'open','high','low','close','volume'}
        missing = needed.difference(set(df.columns))
        if missing:
            raise ValueError(f"CSV missing columns: {sorted(missing)}")
        df = df[list(['open','high','low','close','volume'])].astype(float)
        return MarketData(df=df, symbol=symbol, interval=interval)


class TwelveDataLikeProvider(MarketDataProvider):
    """Placeholder for a REST/WebSocket provider.

    This class is intentionally non-functional by default to avoid any licensing or
    network assumptions. Implement `fetch_df` yourself using your legally licensed
    data source.
    """

    def __init__(self, api_key: str, timezone: str = "Europe/Paris"):
        self.api_key = api_key
        self.timezone = timezone

    def load(self, symbol: str, interval: str = "1min") -> MarketData:
        raise NotImplementedError(
            "TwelveDataLikeProvider is a template. Implement fetch_df() with your data source."
        )
