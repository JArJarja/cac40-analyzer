from __future__ import annotations

import numpy as np
import pandas as pd


def max_drawdown(equity: pd.Series) -> float:
    peak = equity.cummax()
    dd = equity / peak - 1.0
    return float(dd.min())


def sharpe(returns: pd.Series, periods_per_year: int = 252*8*60) -> float:
    # for 1-min returns, periods_per_year is huge; keep it configurable.
    r = returns.dropna()
    if r.std(ddof=0) == 0 or len(r) < 2:
        return float('nan')
    return float((r.mean() / r.std(ddof=0)) * np.sqrt(periods_per_year))


def trade_stats(trades: pd.DataFrame) -> dict:
    if trades.empty:
        return {
            'trades': 0,
            'winrate': float('nan'),
            'avg_net_return': float('nan'),
            'expectancy': float('nan'),
            'profit_factor': float('nan'),
        }
    r = trades['net_return']
    wins = r[r > 0]
    losses = r[r < 0]
    winrate = float((r > 0).mean())
    avg = float(r.mean())
    expectancy = avg
    pf = float(wins.sum() / (-losses.sum())) if (-losses.sum()) > 0 else float('inf')
    return {
        'trades': int(len(trades)),
        'winrate': winrate,
        'avg_net_return': avg,
        'expectancy': expectancy,
        'profit_factor': pf,
        'avg_bars_held': float(trades['bars_held'].mean()),
    }
