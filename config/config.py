"""Configuration management for trading strategy"""

import os
from pathlib import Path
from typing import Dict, Any
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class Config:
    """Trading configuration"""

    # Trading parameters
    SYMBOL: str = os.getenv("SYMBOL", "SPY")
    START_DATE: str = os.getenv("START_DATE", "2020-01-01")
    END_DATE: str = os.getenv("END_DATE", "2024-01-01")
    INITIAL_CAPITAL: float = float(os.getenv("INITIAL_CAPITAL", "100000"))

    # Multi-Timeframe MA Strategy Parameters
    MA7_PERIOD: int = int(os.getenv("MA7_PERIOD", "7"))
    MA13_PERIOD: int = int(os.getenv("MA13_PERIOD", "13"))
    MA40_PERIOD: int = int(os.getenv("MA40_PERIOD", "40"))
    MA144_PERIOD: int = int(os.getenv("MA144_PERIOD", "144"))
    MA169_PERIOD: int = int(os.getenv("MA169_PERIOD", "169"))
    POSITION_SIZE: float = float(os.getenv("POSITION_SIZE", "0.95"))

    # Buy Trigger Parameters
    BREAKOUT_LOOKBACK: int = int(os.getenv("BREAKOUT_LOOKBACK", "20"))
    VOLUME_LOOKBACK: int = int(os.getenv("VOLUME_LOOKBACK", "20"))
    MA144_SLOPE_DAYS: int = int(os.getenv("MA144_SLOPE_DAYS", "5"))
    MA169_SLOPE_DAYS: int = int(os.getenv("MA169_SLOPE_DAYS", "5"))
    SELL_CONFIRMATION_DAYS: int = int(os.getenv("SELL_CONFIRMATION_DAYS", "2"))

    # Backtesting
    COMMISSION: float = float(os.getenv("COMMISSION", "0.001"))
    SLIPPAGE: float = float(os.getenv("SLIPPAGE", "0.0005"))

    # Data source
    DATA_SOURCE: str = os.getenv("DATA_SOURCE", "yahoo")

    # Paths
    PROJECT_ROOT: Path = Path(__file__).parent.parent
    DATA_DIR: Path = PROJECT_ROOT / "data"
    RESULTS_DIR: Path = PROJECT_ROOT / "results"

    @classmethod
    def to_dict(cls) -> Dict[str, Any]:
        """Convert config to dictionary"""
        return {
            "symbol": cls.SYMBOL,
            "start_date": cls.START_DATE,
            "end_date": cls.END_DATE,
            "initial_capital": cls.INITIAL_CAPITAL,
            "ma7_period": cls.MA7_PERIOD,
            "ma13_period": cls.MA13_PERIOD,
            "ma40_period": cls.MA40_PERIOD,
            "ma144_period": cls.MA144_PERIOD,
            "ma169_period": cls.MA169_PERIOD,
            "position_size": cls.POSITION_SIZE,
            "breakout_lookback": cls.BREAKOUT_LOOKBACK,
            "volume_lookback": cls.VOLUME_LOOKBACK,
            "commission": cls.COMMISSION,
            "slippage": cls.SLIPPAGE,
        }

    @classmethod
    def print_config(cls):
        """Print current configuration"""
        print("\n" + "="*50)
        print("TRADING CONFIGURATION")
        print("="*50)
        for key, value in cls.to_dict().items():
            print(f"{key:20s}: {value}")
        print("="*50 + "\n")


# Create directories if they don't exist
Config.DATA_DIR.mkdir(parents=True, exist_ok=True)
Config.RESULTS_DIR.mkdir(parents=True, exist_ok=True)
