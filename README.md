# MA Trading Strategy Backtester

A comprehensive backtesting framework for Moving Average (MA) crossover trading strategies with support for risk management, performance analytics, and easy customization.

## Features

- **Flexible MA Strategy Implementation**: Test various MA periods and combinations
- **Risk Management**: Built-in stop-loss and take-profit mechanisms
- **Comprehensive Analytics**: Sharpe ratio, drawdown, win rate, and more
- **Historical Data**: Automatic fetching and caching from Yahoo Finance
- **Visualization**: Generate performance charts and equity curves
- **Easy Configuration**: Environment-based configuration with sensible defaults
- **Extensible**: Easy to add custom strategies

## Project Structure

```
ma-trading-test-oct25/
├── config/              # Configuration files
│   ├── config.py       # Configuration management
│   └── __init__.py
├── src/
│   ├── strategies/     # Trading strategies
│   │   ├── base_strategy.py      # Base strategy class
│   │   ├── ma_crossover.py       # MA crossover strategies
│   │   └── __init__.py
│   ├── backtesting/    # Backtesting engine
│   │   ├── backtest.py           # Main backtest runner
│   │   └── __init__.py
│   ├── data/           # Data fetching and processing
│   │   ├── data_fetcher.py       # Market data fetcher
│   │   └── __init__.py
│   └── utils/          # Utility functions
├── tests/              # Unit tests
├── notebooks/          # Jupyter notebooks for analysis
├── results/            # Backtest results (charts, JSON)
├── data/               # Cached market data
├── main.py            # Main entry point
├── .env               # Environment configuration
├── .env.example       # Example configuration
├── requirements.txt   # Python dependencies
└── README.md          # This file
```

## Quick Start

### 1. Setup

```bash
# Clone or navigate to the project directory
cd ma-trading-test-oct25

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\\Scripts\\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Configure Strategy

Edit `.env` file to set your strategy parameters:

```bash
# Trading Configuration
SYMBOL=SPY
START_DATE=2020-01-01
END_DATE=2024-01-01
INITIAL_CAPITAL=100000

# Strategy Parameters
FAST_MA_PERIOD=50
SLOW_MA_PERIOD=200
POSITION_SIZE=0.95

# Risk Management
STOP_LOSS_PCT=0.05
TAKE_PROFIT_PCT=0.15
```

### 3. Run Backtest

```bash
# Run the backtest
./venv/bin/python3 main.py

# Or
python3 main.py
```

## Strategy Details

### MA Crossover Strategy

The Moving Average Crossover strategy uses two moving averages:

**Buy Signal (Golden Cross):**
- Fast MA crosses above Slow MA
- Indicates potential uptrend

**Sell Signal (Death Cross):**
- Fast MA crosses below Slow MA
- Indicates potential downtrend

### MA Crossover with Stops

Enhanced version with risk management:
- **Stop Loss**: Exit if price drops X% below entry
- **Take Profit**: Exit if price rises X% above entry
- **Crossover Exit**: Exit on opposite signal

## Configuration Options

| Parameter | Description | Default |
|-----------|-------------|---------|
| `SYMBOL` | Stock ticker symbol | SPY |
| `START_DATE` | Backtest start date | 2020-01-01 |
| `END_DATE` | Backtest end date | 2024-01-01 |
| `INITIAL_CAPITAL` | Starting capital | 100000 |
| `FAST_MA_PERIOD` | Fast MA period | 50 |
| `SLOW_MA_PERIOD` | Slow MA period | 200 |
| `POSITION_SIZE` | Capital % per trade | 0.95 |
| `STOP_LOSS_PCT` | Stop loss % | 0.05 |
| `TAKE_PROFIT_PCT` | Take profit % | 0.15 |
| `COMMISSION` | Commission rate | 0.001 |

## Backtest Metrics

The framework provides comprehensive performance metrics:

- **Total Return**: Overall profit/loss percentage
- **Sharpe Ratio**: Risk-adjusted return measure
- **Max Drawdown**: Largest peak-to-trough decline
- **Win Rate**: Percentage of profitable trades
- **Average Win/Loss**: Average profit and loss per trade
- **Total Trades**: Number of round-trip trades

## Customizing Your Strategy

### Option 1: Modify Existing Strategy

Edit `src/strategies/ma_crossover.py` to change the logic:

```python
def next(self):
    # Add your custom logic here
    if self.crossover > 0:
        # Your buy logic
        self.buy()
```

### Option 2: Create New Strategy

1. Create a new file in `src/strategies/`
2. Inherit from `BaseStrategy`
3. Implement the `next()` method
4. Update `main.py` to use your strategy

```python
from src.strategies.base_strategy import BaseStrategy

class MyCustomStrategy(BaseStrategy):
    def next(self):
        # Your strategy logic
        pass
```

## Testing Different Parameters

Modify `.env` to test different configurations:

```bash
# Test shorter MA periods
FAST_MA_PERIOD=20
SLOW_MA_PERIOD=50

# Test different symbols
SYMBOL=QQQ

# Test different time periods
START_DATE=2015-01-01
END_DATE=2023-01-01
```

## Results

After running a backtest, you'll find:

- **JSON file**: Detailed metrics in `results/`
- **Chart**: Equity curve and signals in `results/`
- **Console output**: Summary of key metrics

## Next Steps

1. **Test Your Strategy**: Run backtests with different parameters
2. **Analyze Results**: Review metrics and charts
3. **Optimize**: Fine-tune parameters for better performance
4. **Implement Live Trading**: Once satisfied, integrate with a broker API

## Common MA Period Combinations

| Fast MA | Slow MA | Use Case |
|---------|---------|----------|
| 10 | 20 | Day trading |
| 20 | 50 | Short-term swing |
| 50 | 200 | Long-term trend |
| 12 | 26 | MACD default |

## Tips for Success

1. **Start Simple**: Test basic MA crossover first
2. **Use Multiple Timeframes**: Test on different date ranges
3. **Consider Transaction Costs**: Include realistic commissions
4. **Avoid Overfitting**: Don't optimize too much on historical data
5. **Combine Indicators**: Consider adding volume, RSI, or other indicators

## Troubleshooting

### No data fetched
- Check internet connection
- Verify symbol exists on Yahoo Finance
- Try different date range

### Import errors
- Ensure virtual environment is activated
- Reinstall requirements: `pip install -r requirements.txt`

### Poor performance
- Try different MA periods
- Adjust position sizing
- Add filters (volume, trend strength)

## Contributing

Feel free to extend this framework:
- Add new strategies
- Implement additional indicators
- Enhance risk management
- Add optimization features

## License

MIT License - feel free to use and modify for your trading needs

## Disclaimer

This is for educational and research purposes only. Past performance does not guarantee future results. Always do your own research and never risk more than you can afford to lose.
