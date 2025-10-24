"""
Multi-Timeframe MA Strategy with Elliott Wave Exit Logic
Implements 5-MA system with sophisticated entry and two-stage exit
"""

import backtrader as bt
from .base_strategy import BaseStrategy


class MultiMAElliottStrategy(BaseStrategy):
    """
    Multi-Timeframe Moving Average Strategy with Elliott Wave-inspired exits

    Entry Logic (ALL Primary Conditions + at least ONE Trigger):
    Primary Conditions:
        - MA144 positive slope (> value 5 days ago)
        - MA169 positive slope (> value 5 days ago)
        - Golden Cross: MA7 > MA13
        - Short-term above medium: MA7 > MA40 AND MA13 > MA40

    Buy Triggers (at least one):
        1. Breakout: Close > 20-day high AND Volume > 20-day avg volume
        2. Momentum: Close > prev Close AND Volume > prev Volume
        3. Pullback: Price touches MA7 AND Close > MA7

    Exit Logic (Two-Stage Elliott Wave):
        Stage 1: Price breaks below MA13 and stays below for 2 days
        Stage 2: Price rallies towards MA13 but fails to break above (rejection)
    """

    params = (
        # MA periods
        ('ma7_period', 7),
        ('ma13_period', 13),
        ('ma40_period', 40),
        ('ma144_period', 144),
        ('ma169_period', 169),

        # Buy trigger parameters
        ('breakout_lookback', 20),
        ('volume_lookback', 20),
        ('ma144_slope_days', 5),
        ('ma169_slope_days', 5),

        # Exit parameters
        ('sell_confirmation_days', 2),

        # Position sizing
        ('position_size', 0.95),
        ('printlog', True),
    )

    def __init__(self):
        """Initialize all indicators and tracking variables"""
        super().__init__()

        # Moving Averages
        self.ma7 = bt.indicators.SimpleMovingAverage(
            self.datas[0].close, period=self.params.ma7_period)
        self.ma13 = bt.indicators.SimpleMovingAverage(
            self.datas[0].close, period=self.params.ma13_period)
        self.ma40 = bt.indicators.SimpleMovingAverage(
            self.datas[0].close, period=self.params.ma40_period)
        self.ma144 = bt.indicators.SimpleMovingAverage(
            self.datas[0].close, period=self.params.ma144_period)
        self.ma169 = bt.indicators.SimpleMovingAverage(
            self.datas[0].close, period=self.params.ma169_period)

        # Volume indicators
        self.avg_volume = bt.indicators.SimpleMovingAverage(
            self.datas[0].volume, period=self.params.volume_lookback)

        # Highest high for breakout detection
        self.highest_high = bt.indicators.Highest(
            self.datas[0].high, period=self.params.breakout_lookback)

        # Track previous values for comparisons
        self.prev_close = None
        self.prev_volume = None

        # Exit tracking (Elliott Wave B-wave logic)
        self.days_below_ma13 = 0
        self.stage1_triggered = False
        self.b_wave_high = None
        self.in_b_wave_rally = False

        self.order = None

    def notify_order(self, order):
        """Handle order notifications"""
        super().notify_order(order)

        if order.status == order.Completed:
            if order.isbuy():
                # Reset exit tracking on new position
                self.days_below_ma13 = 0
                self.stage1_triggered = False
                self.b_wave_high = None
                self.in_b_wave_rally = False

    def check_primary_conditions(self):
        """
        Check if primary market conditions are met

        Returns:
            bool: True if all primary conditions are satisfied
        """
        # Need enough data for MA144/MA169 slope calculation
        if len(self) < max(self.params.ma144_period, self.params.ma169_period) + self.params.ma144_slope_days:
            return False

        # 1. MA144 positive slope
        ma144_now = self.ma144[0]
        ma144_past = self.ma144[-self.params.ma144_slope_days]
        ma144_positive_slope = ma144_now > ma144_past

        # 2. MA169 positive slope
        ma169_now = self.ma169[0]
        ma169_past = self.ma169[-self.params.ma169_slope_days]
        ma169_positive_slope = ma169_now > ma169_past

        # 3. Golden Cross: MA7 > MA13
        golden_cross = self.ma7[0] > self.ma13[0]

        # 4. Short-term above medium-term
        ma7_above_ma40 = self.ma7[0] > self.ma40[0]
        ma13_above_ma40 = self.ma13[0] > self.ma40[0]

        all_conditions = (ma144_positive_slope and
                         ma169_positive_slope and
                         golden_cross and
                         ma7_above_ma40 and
                         ma13_above_ma40)

        if all_conditions and self.params.printlog:
            self.log(f"PRIMARY CONDITIONS MET: MA144 slope={ma144_positive_slope}, "
                    f"MA169 slope={ma169_positive_slope}, GoldenCross={golden_cross}")

        return all_conditions

    def check_buy_triggers(self):
        """
        Check if any of the buy triggers are met

        Returns:
            tuple: (trigger_met: bool, trigger_name: str)
        """
        # Trigger 1: Breakout Confirmation
        close_above_high = self.dataclose[0] > self.highest_high[-1]  # Comparing to yesterday's 20-day high
        volume_above_avg = self.datas[0].volume[0] > self.avg_volume[0]

        if close_above_high and volume_above_avg:
            return True, "Breakout"

        # Trigger 2: Momentum Build-up
        if self.prev_close is not None and self.prev_volume is not None:
            close_increasing = self.dataclose[0] > self.prev_close
            volume_increasing = self.datas[0].volume[0] > self.prev_volume

            if close_increasing and volume_increasing:
                return True, "Momentum"

        # Trigger 3: Pullback Entry
        # Check if price touched or went below MA7 yesterday but closed above it today
        if len(self) > 1:
            prev_low = self.datas[0].low[-1]
            touched_ma7 = prev_low <= self.ma7[-1]
            closed_above_ma7 = self.dataclose[0] > self.ma7[0]

            if touched_ma7 and closed_above_ma7:
                return True, "Pullback"

        return False, None

    def check_exit_conditions(self):
        """
        Check two-stage exit conditions

        Returns:
            tuple: (should_exit: bool, exit_reason: str)
        """
        current_close = self.dataclose[0]

        # Stage 1: Track days below MA13
        if current_close < self.ma13[0]:
            self.days_below_ma13 += 1

            if self.days_below_ma13 >= self.params.sell_confirmation_days:
                if not self.stage1_triggered:
                    self.stage1_triggered = True
                    self.log(f"EXIT STAGE 1 TRIGGERED: {self.days_below_ma13} days below MA13")
                    # Start tracking for B-wave rally
                    self.b_wave_high = current_close
                    self.in_b_wave_rally = True
        else:
            # Price is back above MA13
            if self.days_below_ma13 > 0:
                self.days_below_ma13 = 0  # Reset counter

        # Stage 2: B-wave rally failure (only after Stage 1)
        if self.stage1_triggered and self.in_b_wave_rally:
            # Track the rally high
            if current_close > self.b_wave_high:
                self.b_wave_high = current_close

            # Check if price is approaching MA13 from below
            distance_to_ma13 = abs(current_close - self.ma13[0]) / self.ma13[0]

            # If close to MA13 (within 1%) but fails to break above
            if distance_to_ma13 < 0.01 and current_close < self.ma13[0]:
                # Check if next candle confirms rejection (closes lower)
                if len(self) > 1 and current_close < self.dataclose[-1]:
                    self.log(f"EXIT STAGE 2: B-wave rally failed at MA13, Distance={distance_to_ma13:.4f}")
                    return True, "Stage 2: MA13 Rejection"

        return False, None

    def next(self):
        """Main strategy logic executed for each bar"""

        # Update previous values for next iteration
        if len(self) > 0:
            self.prev_close = self.dataclose[0]
            self.prev_volume = self.datas[0].volume[0]

        # Check if an order is pending
        if self.order:
            return

        # If not in position, check for BUY
        if not self.position:
            # Check primary conditions first
            if self.check_primary_conditions():
                # Check buy triggers
                trigger_met, trigger_name = self.check_buy_triggers()

                if trigger_met:
                    # Calculate position size
                    size = int((self.broker.getvalue() * self.params.position_size) / self.dataclose[0])

                    self.log(f'BUY SIGNAL ({trigger_name}): Price={self.dataclose[0]:.2f}, '
                            f'MA7={self.ma7[0]:.2f}, MA13={self.ma13[0]:.2f}, '
                            f'MA40={self.ma40[0]:.2f}, MA144={self.ma144[0]:.2f}')

                    # Place buy order
                    self.order = self.buy(size=size)

        # If in position, check for SELL
        else:
            should_exit, exit_reason = self.check_exit_conditions()

            if should_exit:
                self.log(f'SELL SIGNAL ({exit_reason}): Price={self.dataclose[0]:.2f}, '
                        f'MA13={self.ma13[0]:.2f}')

                # Place sell order
                self.order = self.sell(size=self.position.size)
