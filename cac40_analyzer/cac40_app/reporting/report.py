from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path
from typing import Dict, Any

import pandas as pd

from ..backtest.metrics import max_drawdown, trade_stats


def make_report(equity: pd.Series, trades: pd.DataFrame, extra: Dict[str, Any] | None = None) -> Dict[str, Any]:
    rets = equity.pct_change().dropna()
    report = {
        'equity_final': float(equity.iloc[-1]),
        'max_drawdown': float(max_drawdown(equity)),
        'trade_stats': trade_stats(trades),
    }
    if extra:
        report['meta'] = extra
    return report


def save_report(report: Dict[str, Any], path: str) -> None:
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
