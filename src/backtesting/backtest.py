"""Backtesting engine using Backtrader"""

import backtrader as bt
import pandas as pd
from typing import Type, Dict, Any, Optional
from datetime import datetime
import matplotlib.pyplot as plt
from pathlib import Path
import json


class Backtester:
    """
    Backtesting engine wrapper for Backtrader

    Handles data loading, strategy execution, and results analysis
    """

    def __init__(
        self,
        initial_cash: float = 100000.0,
        commission: float = 0.001,
        slippage: float = 0.0005
    ):
        """
        Initialize backtester

        Args:
            initial_cash: Starting capital
            commission: Commission rate (0.001 = 0.1%)
            slippage: Slippage rate (0.0005 = 0.05%)
        """
        self.initial_cash = initial_cash
        self.commission = commission
        self.slippage = slippage
        self.cerebro = None
        self.results = None

    def setup(self, data: pd.DataFrame, strategy_class: Type[bt.Strategy], **strategy_params):
        """
        Set up the backtest environment

        Args:
            data: DataFrame with OHLCV data
            strategy_class: Strategy class to backtest
            **strategy_params: Parameters to pass to strategy
        """
        # Initialize Cerebro
        self.cerebro = bt.Cerebro()

        # Add strategy
        self.cerebro.addstrategy(strategy_class, **strategy_params)

        # Convert DataFrame to Backtrader format
        data_feed = bt.feeds.PandasData(
            dataname=data,
            datetime='datetime',
            open='open',
            high='high',
            low='low',
            close='close',
            volume='volume',
            openinterest=-1
        )

        # Add data feed
        self.cerebro.adddata(data_feed)

        # Set initial cash
        self.cerebro.broker.setcash(self.initial_cash)

        # Set commission
        self.cerebro.broker.setcommission(commission=self.commission)

        # Add analyzers
        self.cerebro.addanalyzer(bt.analyzers.SharpeRatio, _name='sharpe')
        self.cerebro.addanalyzer(bt.analyzers.DrawDown, _name='drawdown')
        self.cerebro.addanalyzer(bt.analyzers.Returns, _name='returns')
        self.cerebro.addanalyzer(bt.analyzers.TradeAnalyzer, _name='trades')
        self.cerebro.addanalyzer(bt.analyzers.TimeReturn, _name='time_return')

    def run(self) -> Dict[str, Any]:
        """
        Run the backtest

        Returns:
            Dictionary with backtest results
        """
        if self.cerebro is None:
            raise ValueError("Backtest not set up. Call setup() first.")

        print(f'\nStarting Portfolio Value: ${self.cerebro.broker.getvalue():,.2f}')

        # Run backtest
        self.results = self.cerebro.run()

        final_value = self.cerebro.broker.getvalue()
        print(f'Final Portfolio Value: ${final_value:,.2f}')

        # Extract results
        strat = self.results[0]
        results_dict = self._extract_results(strat, final_value)

        return results_dict

    def _extract_results(self, strat, final_value: float) -> Dict[str, Any]:
        """Extract and format results from analyzers"""

        # Basic metrics
        total_return = ((final_value - self.initial_cash) / self.initial_cash) * 100

        results = {
            'initial_capital': self.initial_cash,
            'final_value': final_value,
            'total_return': total_return,
            'total_return_pct': f'{total_return:.2f}%',
        }

        # Sharpe Ratio
        try:
            sharpe = strat.analyzers.sharpe.get_analysis()
            results['sharpe_ratio'] = sharpe.get('sharperatio', None)
        except:
            results['sharpe_ratio'] = None

        # Drawdown
        try:
            dd = strat.analyzers.drawdown.get_analysis()
            results['max_drawdown'] = dd.get('max', {}).get('drawdown', None)
            results['max_drawdown_pct'] = f"{dd.get('max', {}).get('drawdown', 0):.2f}%"
        except:
            results['max_drawdown'] = None

        # Trade Analysis
        try:
            trades = strat.analyzers.trades.get_analysis()
            total_trades = trades.get('total', {}).get('total', 0)
            won_trades = trades.get('won', {}).get('total', 0)
            lost_trades = trades.get('lost', {}).get('total', 0)

            results['total_trades'] = total_trades
            results['won_trades'] = won_trades
            results['lost_trades'] = lost_trades
            results['win_rate'] = (won_trades / total_trades * 100) if total_trades > 0 else 0
            results['win_rate_pct'] = f"{results['win_rate']:.2f}%"

            # Average win/loss
            if won_trades > 0:
                results['avg_win'] = trades.get('won', {}).get('pnl', {}).get('average', 0)
            else:
                results['avg_win'] = 0

            if lost_trades > 0:
                results['avg_loss'] = trades.get('lost', {}).get('pnl', {}).get('average', 0)
            else:
                results['avg_loss'] = 0

        except Exception as e:
            print(f"Error extracting trade analysis: {e}")
            results['total_trades'] = 0

        return results

    def plot(self, save_path: Optional[Path] = None):
        """
        Plot backtest results

        Args:
            save_path: Path to save plot (if None, displays plot)
        """
        if self.cerebro is None:
            raise ValueError("No backtest to plot. Run backtest first.")

        fig = self.cerebro.plot(style='candlestick')[0][0]

        if save_path:
            plt.savefig(save_path, dpi=150, bbox_inches='tight')
            print(f"Plot saved to {save_path}")
        else:
            plt.show()

    def print_results(self, results: Dict[str, Any]):
        """Print formatted results"""
        print("\n" + "="*60)
        print("BACKTEST RESULTS")
        print("="*60)
        print(f"Initial Capital:     ${results['initial_capital']:,.2f}")
        print(f"Final Value:         ${results['final_value']:,.2f}")
        print(f"Total Return:        {results['total_return_pct']}")
        print("-"*60)
        print(f"Total Trades:        {results['total_trades']}")
        print(f"Won Trades:          {results['won_trades']}")
        print(f"Lost Trades:         {results['lost_trades']}")
        print(f"Win Rate:            {results['win_rate_pct']}")
        print(f"Average Win:         ${results.get('avg_win', 0):,.2f}")
        print(f"Average Loss:        ${results.get('avg_loss', 0):,.2f}")
        print("-"*60)
        if results.get('sharpe_ratio'):
            print(f"Sharpe Ratio:        {results['sharpe_ratio']:.3f}")
        if results.get('max_drawdown'):
            print(f"Max Drawdown:        {results['max_drawdown_pct']}")
        print("="*60 + "\n")

    def save_results(self, results: Dict[str, Any], filepath: Path):
        """Save results to JSON file"""
        # Convert non-serializable values
        results_copy = results.copy()

        with open(filepath, 'w') as f:
            json.dump(results_copy, f, indent=2, default=str)

        print(f"Results saved to {filepath}")
