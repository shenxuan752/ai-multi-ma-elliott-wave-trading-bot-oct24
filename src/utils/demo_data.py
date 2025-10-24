"""Generate demo data for testing when Yahoo Finance is unavailable"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta


def generate_demo_data(
    symbol: str = "SPY",
    start_date: str = "2020-01-01",
    end_date: str = "2024-01-01",
    initial_price: float = 300.0,
    volatility: float = 0.02,
    trend: float = 0.0002
) -> pd.DataFrame:
    """
    Generate realistic demo OHLCV data

    Args:
        symbol: Symbol name
        start_date: Start date
        end_date: End date
        initial_price: Starting price
        volatility: Daily volatility
        trend: Upward trend factor

    Returns:
        DataFrame with OHLCV data
    """
    # Parse dates
    start = pd.to_datetime(start_date)
    end = pd.to_datetime(end_date)

    # Generate date range (trading days only)
    dates = pd.bdate_range(start=start, end=end)

    # Generate price data with random walk + trend
    np.random.seed(42)  # For reproducibility
    n = len(dates)

    # Generate returns
    returns = np.random.normal(trend, volatility, n)
    prices = initial_price * np.exp(np.cumsum(returns))

    # Generate OHLCV data
    data = []
    for i, date in enumerate(dates):
        close = prices[i]

        # Generate Open, High, Low based on Close
        daily_volatility = volatility * close
        open_price = close + np.random.normal(0, daily_volatility * 0.5)
        high = max(open_price, close) + abs(np.random.normal(0, daily_volatility * 0.3))
        low = min(open_price, close) - abs(np.random.normal(0, daily_volatility * 0.3))

        # Generate volume
        base_volume = 100_000_000
        volume = int(base_volume * (1 + np.random.normal(0, 0.3)))

        data.append({
            'datetime': date,
            'open': round(open_price, 2),
            'high': round(high, 2),
            'low': round(low, 2),
            'close': round(close, 2),
            'volume': volume,
            'dividends': 0.0,
            'stock splits': 0.0
        })

    df = pd.DataFrame(data)

    print(f"\n📊 Generated demo data for {symbol}: {len(df)} bars")
    print(f"   Date range: {df['datetime'].min().date()} to {df['datetime'].max().date()}")
    print(f"   Price range: ${df['close'].min():.2f} - ${df['close'].max():.2f}\n")

    return df


if __name__ == "__main__":
    # Test demo data generation
    df = generate_demo_data()
    print(df.head())
    print(f"\nShape: {df.shape}")
