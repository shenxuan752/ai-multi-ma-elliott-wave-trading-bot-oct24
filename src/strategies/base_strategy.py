"""Base strategy class for all trading strategies"""

import backtrader as bt


class BaseStrategy(bt.Strategy):
    """
    Abstract base class for trading strategies

    All custom strategies should inherit from this class
    and implement the required methods
    """

    params = (
        ('printlog', False),  # Print trade logs
    )

    def __init__(self):
        """Initialize strategy - subclasses should call super().__init__()"""
        self.dataclose = self.datas[0].close
        self.order = None
        self.buy_price = None
        self.buy_comm = None

    def log(self, txt, dt=None):
        """Logging function"""
        if self.params.printlog:
            dt = dt or self.datas[0].datetime.date(0)
            print(f'{dt.isoformat()} {txt}')

    def notify_order(self, order):
        """
        Notification of order status

        Triggered when an order is submitted/accepted/completed/canceled/margin/rejected
        """
        if order.status in [order.Submitted, order.Accepted]:
            # Order submitted/accepted - no action required
            return

        # Check if an order has been completed
        if order.status in [order.Completed]:
            if order.isbuy():
                self.log(f'BUY EXECUTED, Price: {order.executed.price:.2f}, '
                        f'Cost: {order.executed.value:.2f}, '
                        f'Comm: {order.executed.comm:.2f}')
                self.buy_price = order.executed.price
                self.buy_comm = order.executed.comm
            elif order.issell():
                self.log(f'SELL EXECUTED, Price: {order.executed.price:.2f}, '
                        f'Cost: {order.executed.value:.2f}, '
                        f'Comm: {order.executed.comm:.2f}')

            self.bar_executed = len(self)

        elif order.status in [order.Canceled, order.Margin, order.Rejected]:
            self.log('Order Canceled/Margin/Rejected')

        # Reset order
        self.order = None

    def notify_trade(self, trade):
        """Notification of trade status"""
        if not trade.isclosed:
            return

        self.log(f'TRADE PROFIT, GROSS: {trade.pnl:.2f}, NET: {trade.pnlcomm:.2f}')

    def next(self):
        """
        Main strategy logic - called for each bar

        Subclasses should override this method
        """
        pass

    def stop(self):
        """Called when backtest ends"""
        self.log(f'(Final Value: {self.broker.getvalue():.2f})', dt=self.datas[0].datetime.date(0))
