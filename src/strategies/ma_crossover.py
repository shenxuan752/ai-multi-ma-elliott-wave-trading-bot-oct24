"""Moving Average Crossover Strategy"""

import backtrader as bt
from .base_strategy import BaseStrategy


class MACrossoverStrategy(BaseStrategy):
    """
    Moving Average Crossover Strategy

    BUY Signal: Fast MA crosses above Slow MA (Golden Cross)
    SELL Signal: Fast MA crosses below Slow MA (Death Cross)

    Parameters:
        fast_period: Period for fast moving average (default: 50)
        slow_period: Period for slow moving average (default: 200)
        position_size: Fraction of capital to use (default: 0.95)
    """

    params = (
        ('fast_period', 50),
        ('slow_period', 200),
        ('position_size', 0.95),
        ('printlog', True),
    )

    def __init__(self):
        """Initialize indicators and signals"""
        super().__init__()

        # Add moving average indicators
        self.fast_ma = bt.indicators.SimpleMovingAverage(
            self.datas[0].close,
            period=self.params.fast_period
        )

        self.slow_ma = bt.indicators.SimpleMovingAverage(
            self.datas[0].close,
            period=self.params.slow_period
        )

        # Crossover signal
        self.crossover = bt.indicators.CrossOver(self.fast_ma, self.slow_ma)

        # Track order
        self.order = None

    def next(self):
        """Execute strategy logic for each bar"""

        # Check if an order is pending
        if self.order:
            return

        # Check if we are in the market
        if not self.position:
            # We are not in the market - check for BUY signal
            if self.crossover > 0:  # Fast MA crossed above Slow MA
                # Calculate position size
                size = int((self.broker.getvalue() * self.params.position_size) / self.dataclose[0])

                # Log the signal
                self.log(f'BUY SIGNAL, Price: {self.dataclose[0]:.2f}, '
                        f'Fast MA: {self.fast_ma[0]:.2f}, Slow MA: {self.slow_ma[0]:.2f}')

                # Place buy order
                self.order = self.buy(size=size)

        else:
            # We are in the market - check for SELL signal
            if self.crossover < 0:  # Fast MA crossed below Slow MA
                # Log the signal
                self.log(f'SELL SIGNAL, Price: {self.dataclose[0]:.2f}, '
                        f'Fast MA: {self.fast_ma[0]:.2f}, Slow MA: {self.slow_ma[0]:.2f}')

                # Place sell order (close position)
                self.order = self.sell(size=self.position.size)


class MACrossoverWithStops(MACrossoverStrategy):
    """
    MA Crossover Strategy with Stop Loss and Take Profit

    Additional Parameters:
        stop_loss: Stop loss percentage (default: 0.05 = 5%)
        take_profit: Take profit percentage (default: 0.15 = 15%)
    """

    params = (
        ('fast_period', 50),
        ('slow_period', 200),
        ('position_size', 0.95),
        ('stop_loss', 0.05),
        ('take_profit', 0.15),
        ('printlog', True),
    )

    def __init__(self):
        """Initialize strategy with stops"""
        super().__init__()
        self.stop_price = None
        self.take_profit_price = None

    def notify_order(self, order):
        """Override to handle stop orders"""
        super().notify_order(order)

        # Set stop loss and take profit when buy order is executed
        if order.status == order.Completed and order.isbuy():
            self.stop_price = order.executed.price * (1 - self.params.stop_loss)
            self.take_profit_price = order.executed.price * (1 + self.params.take_profit)

            self.log(f'Stop Loss: {self.stop_price:.2f}, '
                    f'Take Profit: {self.take_profit_price:.2f}')

    def next(self):
        """Execute strategy with stop loss and take profit"""

        # Check if an order is pending
        if self.order:
            return

        # If we have a position, check stops first
        if self.position:
            current_price = self.dataclose[0]

            # Check stop loss
            if current_price <= self.stop_price:
                self.log(f'STOP LOSS HIT at {current_price:.2f}')
                self.order = self.sell(size=self.position.size)
                return

            # Check take profit
            if current_price >= self.take_profit_price:
                self.log(f'TAKE PROFIT HIT at {current_price:.2f}')
                self.order = self.sell(size=self.position.size)
                return

            # Check for crossover sell signal
            if self.crossover < 0:
                self.log(f'SELL SIGNAL, Price: {current_price:.2f}')
                self.order = self.sell(size=self.position.size)
                return

        else:
            # Not in position - check for buy signal
            if self.crossover > 0:
                size = int((self.broker.getvalue() * self.params.position_size) / self.dataclose[0])
                self.log(f'BUY SIGNAL, Price: {self.dataclose[0]:.2f}')
                self.order = self.buy(size=size)
