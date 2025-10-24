"""Data fetcher for historical market data"""

import pandas as pd
import yfinance as yf
from datetime import datetime
from typing import Optional
from pathlib import Path
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class DataFetcher:
    """Fetch and cache historical market data"""

    def __init__(self, data_dir: Optional[Path] = None):
        self.data_dir = data_dir or Path("data")
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def fetch_yahoo(
        self,
        symbol: str,
        start_date: str,
        end_date: str,
        interval: str = "1d"
    ) -> pd.DataFrame:
        """
        Fetch data from Yahoo Finance

        Args:
            symbol: Stock symbol (e.g., 'SPY', 'AAPL')
            start_date: Start date in 'YYYY-MM-DD' format
            end_date: End date in 'YYYY-MM-DD' format
            interval: Data interval ('1d', '1h', '5m', etc.)

        Returns:
            DataFrame with OHLCV data
        """
        logger.info(f"Fetching {symbol} data from {start_date} to {end_date}")

        try:
            ticker = yf.Ticker(symbol)
            df = ticker.history(
                start=start_date,
                end=end_date,
                interval=interval
            )

            if df.empty:
                raise ValueError(f"No data found for {symbol}")

            # Clean up column names
            df.columns = [col.lower() for col in df.columns]

            # Reset index to have date as a column
            df.reset_index(inplace=True)
            df.rename(columns={'date': 'datetime'}, inplace=True)

            logger.info(f"Fetched {len(df)} rows for {symbol}")

            return df

        except Exception as e:
            logger.error(f"Error fetching data: {e}")
            raise

    def save_to_csv(self, df: pd.DataFrame, filename: str):
        """Save DataFrame to CSV"""
        filepath = self.data_dir / filename
        df.to_csv(filepath, index=False)
        logger.info(f"Data saved to {filepath}")

    def load_from_csv(self, filename: str) -> pd.DataFrame:
        """Load DataFrame from CSV"""
        filepath = self.data_dir / filename
        if not filepath.exists():
            raise FileNotFoundError(f"File not found: {filepath}")

        df = pd.read_csv(filepath)
        df['datetime'] = pd.to_datetime(df['datetime'])
        logger.info(f"Data loaded from {filepath}")
        return df

    def get_data(
        self,
        symbol: str,
        start_date: str,
        end_date: str,
        use_cache: bool = True
    ) -> pd.DataFrame:
        """
        Get data with caching support

        Args:
            symbol: Stock symbol
            start_date: Start date
            end_date: End date
            use_cache: Use cached data if available

        Returns:
            DataFrame with OHLCV data
        """
        cache_filename = f"{symbol}_{start_date}_{end_date}.csv"

        # Try to load from cache
        if use_cache:
            try:
                return self.load_from_csv(cache_filename)
            except FileNotFoundError:
                pass

        # Fetch fresh data
        try:
            df = self.fetch_yahoo(symbol, start_date, end_date)
        except Exception as e:
            logger.warning(f"Yahoo Finance failed, using demo data: {e}")
            from src.utils.demo_data import generate_demo_data
            df = generate_demo_data(symbol, start_date, end_date)

        # Cache it
        if use_cache:
            self.save_to_csv(df, cache_filename)

        return df


if __name__ == "__main__":
    # Test the data fetcher
    fetcher = DataFetcher()
    df = fetcher.get_data("SPY", "2023-01-01", "2024-01-01")

    print("\nData sample:")
    print(df.head())
    print(f"\nShape: {df.shape}")
    print(f"\nColumns: {df.columns.tolist()}")
