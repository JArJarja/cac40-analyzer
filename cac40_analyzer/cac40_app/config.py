from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Optional

import yaml


@dataclass
class AppConfig:
    timezone: str = "Europe/Paris"
    symbol: str = "CAC40"
    data_provider: str = "csv"  # csv | twelvedata_like
    csv_path: str = "data/sample_px1_1min.csv"
    api_key: Optional[str] = None
    # backtest defaults
    fee_bps: float = 1.0
    slippage_bps: float = 1.0
    max_hold_bars: int = 60


def load_config(path: Optional[str] = None) -> AppConfig:
    cfg = AppConfig()
    if path and os.path.exists(path):
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f) or {}
        for k, v in data.items():
            if hasattr(cfg, k):
                setattr(cfg, k, v)
    # env overrides
    cfg.api_key = os.getenv("CLAUDE_API_KEY", cfg.api_key)
    cfg.csv_path = os.getenv("CAC40_CSV_PATH", cfg.csv_path)
    return cfg
