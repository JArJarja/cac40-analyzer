import pandas as pd
import numpy as np

from cac40_app.backtest.engine import run_backtest


def test_backtest_runs():
    idx = pd.date_range('2026-01-01', periods=200, freq='min', tz='Europe/Paris')
    price = 100 + np.cumsum(np.random.normal(0, 0.1, size=len(idx)))
    df = pd.DataFrame({
        'open': price,
        'high': price + 0.05,
        'low': price - 0.05,
        'close': price,
        'volume': 1000,
    }, index=idx)
    signals = pd.DataFrame({'signal': 0, 'confidence': 0.0, 'rationale': '', 'stop': 0.02, 'takeprofit': 0.05}, index=idx)
    signals.iloc[50:55, signals.columns.get_loc('signal')] = 1
    res = run_backtest(df, signals, fee_bps=0, slippage_bps=0, max_hold_bars=10)
    assert res.equity_curve.iloc[-1] > 0
    assert 'net_return' in res.trades.columns if not res.trades.empty else True
