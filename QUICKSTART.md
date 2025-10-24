# Quick Start Guide

## Your MA Trading Backtester is Ready! 🚀

The framework has been successfully set up and tested. Here's what you need to know:

## First Test Results

Your strategy just completed its first backtest on demo SPY data (2020-2024):

- **Initial Capital**: $100,000
- **Final Value**: $101,531
- **Total Return**: +1.53%
- **Total Trades**: 3
- **Win Rate**: 33.33%
- **Max Drawdown**: -16.52%

## How to Use

### 1. Run a Backtest

```bash
# Activate virtual environment
source venv/bin/activate  # or: ./venv/bin/activate

# Run backtest
python3 main.py
```

### 2. Customize Your Strategy

Edit `.env` file:

```bash
# Try different MA periods
FAST_MA_PERIOD=20
SLOW_MA_PERIOD=50

# Test different symbols
SYMBOL=AAPL

# Adjust risk parameters
STOP_LOSS_PCT=0.03     # 3% stop loss
TAKE_PROFIT_PCT=0.10   # 10% take profit
```

### 3. View Results

After each backtest, check the `results/` directory:
- `backtest_SPY_20240101.json` - Detailed metrics
- `backtest_SPY_20240101.png` - Performance chart (if generated)

##Next Steps - Implement Your Strategy

Now that the framework is ready, here's how to add YOUR trading strategy:

### Option 1: Modify MA Strategy

Edit `src/strategies/ma_crossover.py`:

```python
def next(self):
    # Your custom logic here

    # Example: Add volume filter
    if self.crossover > 0 and self.data.volume[0] > average_volume:
        self.buy()
```

### Option 2: Create New Strategy

1. Create `src/strategies/my_strategy.py`:

```python
from .base_strategy import BaseStrategy
import backtrader as bt

class MyStrategy(BaseStrategy):
    params = (
        ('my_param', 10),
        ('printlog', True),
    )

    def __init__(self):
        super().__init__()
        # Add your indicators here
        self.indicator = bt.indicators.RSI(period=14)

    def next(self):
        # Your trading logic
        if not self.position:
            if self.indicator > 70:
                self.buy()
        else:
            if self.indicator < 30:
                self.sell()
```

2. Update `main.py`:

```python
from src.strategies.my_strategy import MyStrategy

# In the setup() call:
backtester.setup(
    data=data,
    strategy_class=MyStrategy,  # Use your strategy
    my_param=10,
    printlog=True
)
```

## Understanding the Results

### Key Metrics Explained

- **Total Return**: Overall profit/loss percentage
- **Sharpe Ratio**: Risk-adjusted returns (higher is better)
- **Max Drawdown**: Worst peak-to-valley decline
- **Win Rate**: Percentage of profitable trades
- **Avg Win/Loss**: Average profit/loss per trade

### What to Look For

**Good Strategy Signs:**
- Positive total return
- Sharpe ratio > 1.0
- Win rate > 50%
- Max drawdown < 20%
- Consistent performance across time periods

**Red Flags:**
- Very high win rate (>90%) - may be overfitted
- Large drawdowns
- Few trades (<10) - not enough data
- Negative Sharpe ratio

## Common Adjustments

### Improve Performance

1. **Tune MA Periods**:
   - Shorter = More trades, more noise
   - Longer = Fewer trades, clearer trends

2. **Add Filters**:
   - Volume confirmation
   - Trend strength (ADX)
   - Volatility filters

3. **Risk Management**:
   - Tighter stops for volatile markets
   - Position sizing based on volatility

### Test Robustness

```bash
# Test on different time periods
START_DATE=2018-01-01
END_DATE=2020-01-01

# Test on different symbols
SYMBOL=QQQ
SYMBOL=TLT
SYMBOL=GLD
```

## Data Sources

The framework uses Yahoo Finance by default. If Yahoo is down, it automatically generates demo data for testing.

To use your own CSV data:
1. Place CSV file in `data/` directory
2. Modify `main.py` to use `fetcher.load_from_csv("your_file.csv")`

## Project Structure

```
ma-trading-test-oct25/
├── src/
│   ├── strategies/      ← YOUR STRATEGIES GO HERE
│   ├── backtesting/     ← Backtest engine
│   ├── data/            ← Data fetcher
│   └── utils/           ← Helper functions
├── results/             ← Backtest outputs
├── data/                ← Cached market data
├── main.py              ← Run this!
└── .env                 ← Configure this!
```

## Tips

1. **Start Simple**: Test basic MA crossover first
2. **Paper Trade**: Verify on recent data before going live
3. **Multiple Timeframes**: Test on 1-year, 3-year, 5-year periods
4. **Transaction Costs**: Include realistic commissions
5. **Forward Test**: Reserve recent data for validation

## Troubleshooting

**No data fetched?**
- Framework will auto-generate demo data
- Check internet connection for real data
- Verify symbol exists

**Strategy not working?**
- Check console output for trade logs
- Verify `printlog=True` in strategy params
- Review logic in `next()` method

**Poor results?**
- Try different MA periods
- Add trend/volume filters
- Adjust position sizing

## Ready to Go Live?

Once you're happy with backtest results:

1. Test on recent/unseen data
2. Paper trade for 1-3 months
3. Start with small position sizes
4. Monitor and adjust

## Support

Check these files for more info:
- `README.md` - Full documentation
- `src/strategies/ma_crossover.py` - Strategy examples
- `config/config.py` - All configuration options

---

**You're all set! Now go test your strategy and refine it until you find a winner!** 🎯
