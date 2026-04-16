from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Dict, Any

import numpy as np
import pandas as pd


@dataclass
class Trade:
    entry_time: pd.Timestamp
    exit_time: pd.Timestamp
    direction: int
    entry_price: float
    exit_price: float
    gross_return: float
    net_return: float
    reason: str
    bars_held: int


@dataclass
class BacktestResult:
    equity_curve: pd.Series
    trades: pd.DataFrame
    params: Dict[str, Any]


def _apply_costs(ret: float, fee_bps: float, slippage_bps: float) -> float:
    # Apply costs on round-trip basis (entry+exit)
    cost = 2 * (fee_bps + slippage_bps) / 10000.0
    return ret - cost


def run_backtest(df: pd.DataFrame,
                 signals: pd.DataFrame,
                 fee_bps: float = 1.0,
                 slippage_bps: float = 1.0,
                 max_hold_bars: int = 60) -> BacktestResult:
    """Simple event-driven backtest.

    Assumptions:
    - Enter at next bar open after signal
    - Exit when stop/takeprofit hit intra-bar using high/low, else after max_hold_bars
    - One position at a time
    """
    idx = df.index
    open_ = df['open'].values
    high = df['high'].values
    low = df['low'].values
    close = df['close'].values

    sig = signals['signal'].values.astype(int)
    stop = signals['stop'].values.astype(float)
    tp = signals['takeprofit'].values.astype(float)
    rationale = signals['rationale'].fillna('').values

    position = 0
    entry_i = None
    entry_price = None
    entry_time = None
    stop_level = None
    tp_level = None
    entry_reason = None

    equity = [1.0]
    equity_index = [idx[0]]
    trades = []

    for i in range(1, len(idx) - 1):
        # update equity mark-to-market (close) if in position
        if position != 0 and entry_price is not None:
            mtm = (close[i] / entry_price - 1.0) * position
            equity.append(equity[-1] * (1.0 + mtm))
            equity_index.append(idx[i])
        else:
            equity.append(equity[-1])
            equity_index.append(idx[i])

        # entry
        if position == 0 and sig[i] != 0:
            position = int(sig[i])
            entry_i = i + 1  # next bar open
            entry_price = float(open_[entry_i])
            entry_time = idx[entry_i]
            s = float(stop[i])
            t = float(tp[i])
            stop_level = entry_price * (1.0 - s * position)  # note: position sign
            tp_level = entry_price * (1.0 + t * position)
            entry_reason = rationale[i] or "signal"
            continue

        # exit conditions
        if position != 0 and entry_i is not None:
            bars_held = (i - entry_i)
            hit_stop = False
            hit_tp = False
            exit_price = None
            exit_reason = None

            # check stop/tp using high/low of current bar
            if position == 1:
                if low[i] <= stop_level:
                    hit_stop = True
                    exit_price = float(stop_level)
                    exit_reason = "stop"
                elif high[i] >= tp_level:
                    hit_tp = True
                    exit_price = float(tp_level)
                    exit_reason = "takeprofit"
            else:
                # short: stop if high >= stop_level (price up), tp if low <= tp_level (price down)
                if high[i] >= stop_level:
                    hit_stop = True
                    exit_price = float(stop_level)
                    exit_reason = "stop"
                elif low[i] <= tp_level:
                    hit_tp = True
                    exit_price = float(tp_level)
                    exit_reason = "takeprofit"

            if (hit_stop or hit_tp) or (bars_held >= max_hold_bars):
                if exit_price is None:
                    exit_price = float(close[i])
                    exit_reason = "time"
                gross = (exit_price / entry_price - 1.0) * position
                net = _apply_costs(gross, fee_bps, slippage_bps)

                trades.append({
                    'entry_time': entry_time,
                    'exit_time': idx[i],
                    'direction': position,
                    'entry_price': entry_price,
                    'exit_price': exit_price,
                    'gross_return': gross,
                    'net_return': net,
                    'reason': exit_reason,
                    'bars_held': int(bars_held),
                    'entry_rationale': entry_reason,
                })

                # update equity at exit (apply net return on equity at entry, approx)
                equity[-1] = equity[-1] * (1.0 + net)

                # reset
                position = 0
                entry_i = None
                entry_price = None
                entry_time = None
                stop_level = None
                tp_level = None
                entry_reason = None

    equity_curve = pd.Series(equity, index=pd.DatetimeIndex(equity_index))
    trades_df = pd.DataFrame(trades)
    params = {'fee_bps': fee_bps, 'slippage_bps': slippage_bps, 'max_hold_bars': max_hold_bars}
    return BacktestResult(equity_curve=equity_curve, trades=trades_df, params=params)
