#!/usr/bin/env python3
"""
MA Trading Strategy Backtester
Main entry point for running backtests
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from config import Config
from src.data.data_fetcher import DataFetcher
from src.backtesting.backtest import Backtester
from src.strategies.multi_ma_elliott import MultiMAElliottStrategy


def main():
    """Main function to run backtest"""

    # Print configuration
    Config.print_config()

    # Initialize data fetcher
    print("📊 Fetching market data...")
    fetcher = DataFetcher(data_dir=Config.DATA_DIR)

    # Get data
    data = fetcher.get_data(
        symbol=Config.SYMBOL,
        start_date=Config.START_DATE,
        end_date=Config.END_DATE,
        use_cache=True
    )

    print(f"✓ Loaded {len(data)} bars of {Config.SYMBOL} data\n")

    # Initialize backtester
    print("🚀 Setting up backtest...")
    backtester = Backtester(
        initial_cash=Config.INITIAL_CAPITAL,
        commission=Config.COMMISSION,
        slippage=Config.SLIPPAGE
    )

    # Set up backtest with Multi-MA Elliott Wave strategy
    backtester.setup(
        data=data,
        strategy_class=MultiMAElliottStrategy,
        ma7_period=Config.MA7_PERIOD,
        ma13_period=Config.MA13_PERIOD,
        ma40_period=Config.MA40_PERIOD,
        ma144_period=Config.MA144_PERIOD,
        ma169_period=Config.MA169_PERIOD,
        breakout_lookback=Config.BREAKOUT_LOOKBACK,
        volume_lookback=Config.VOLUME_LOOKBACK,
        ma144_slope_days=Config.MA144_SLOPE_DAYS,
        ma169_slope_days=Config.MA169_SLOPE_DAYS,
        sell_confirmation_days=Config.SELL_CONFIRMATION_DAYS,
        position_size=Config.POSITION_SIZE,
        printlog=True  # Print trade logs
    )

    print("✓ Backtest configured\n")

    # Run backtest
    print("⏳ Running backtest...\n")
    results = backtester.run()

    # Print results
    backtester.print_results(results)

    # Save results
    timestamp = data['datetime'].iloc[-1].strftime('%Y%m%d')
    results_file = Config.RESULTS_DIR / f"backtest_{Config.SYMBOL}_{timestamp}.json"
    backtester.save_results(results, results_file)

    # Plot results
    print("📈 Generating plot...")
    plot_file = Config.RESULTS_DIR / f"backtest_{Config.SYMBOL}_{timestamp}.png"
    try:
        backtester.plot(save_path=plot_file)
    except Exception as e:
        print(f"⚠ Could not generate plot: {e}")

    print("\n✅ Backtest complete!")
    print(f"📁 Results saved to: {Config.RESULTS_DIR}")


if __name__ == "__main__":
    main()
