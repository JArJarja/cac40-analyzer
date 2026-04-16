from __future__ import annotations

import argparse
from pathlib import Path

from dotenv import load_dotenv

from .config import load_config
from .data.providers import CSVProvider
from .strategies.breakout import BreakoutStrategy
from .strategies.mean_reversion import MeanReversionStrategy
from .strategies.momentum import MomentumStrategy
from .backtest.engine import run_backtest
from .reporting.report import make_report, save_report


def build_strategy(name: str):
    name = name.lower().strip()
    if name == 'breakout':
        return BreakoutStrategy()
    if name in ('mean_reversion', 'meanreversion', 'mr'):
        return MeanReversionStrategy()
    if name == 'momentum':
        return MomentumStrategy()
    raise ValueError(f"Unknown strategy: {name}")


def main():
    load_dotenv()
    p = argparse.ArgumentParser(
        prog='cac40-analyzer',
        description='CAC40 Analyzer (educational): signals + backtest + reports (NO live trading).'
    )
    p.add_argument('--config', default=None, help='Path to YAML config')
    sub = p.add_subparsers(dest='cmd', required=True)

    bt = sub.add_parser('backtest', help='Run a backtest on a CSV file')
    bt.add_argument('--csv', required=False, help='Path to OHLCV CSV (timestamp,open,high,low,close,volume)')
    bt.add_argument('--strategy', default='breakout', help='breakout | mean_reversion | momentum')
    bt.add_argument('--fee-bps', type=float, default=None)
    bt.add_argument('--slippage-bps', type=float, default=None)
    bt.add_argument('--max-hold-bars', type=int, default=None)
    bt.add_argument('--out', default='outputs/report.json', help='Where to write the JSON report')

    args = p.parse_args()
    cfg = load_config(args.config)

    if args.cmd == 'backtest':
        csv_path = args.csv or cfg.csv_path
        provider = CSVProvider(csv_path, timezone=cfg.timezone)
        md = provider.load(cfg.symbol)

        strat = build_strategy(args.strategy)
        sigs = strat.generate_signals(md.df)

        fee = cfg.fee_bps if args.fee_bps is None else args.fee_bps
        slip = cfg.slippage_bps if args.slippage_bps is None else args.slippage_bps
        mh = cfg.max_hold_bars if args.max_hold_bars is None else args.max_hold_bars

        res = run_backtest(md.df, sigs, fee_bps=fee, slippage_bps=slip, max_hold_bars=mh)
        report = make_report(res.equity_curve, res.trades, extra={
            'strategy': strat.name,
            'csv': str(Path(csv_path).resolve()),
            'params': res.params,
        })
        save_report(report, args.out)
        print('Report written to', args.out)
        print(report)


if __name__ == '__main__':
    main()
