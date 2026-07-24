"""
Strategy: turns price history into a raw trading signal.

This module is intentionally decoupled from risk/portfolio concerns —
it only answers "what would I do given the data?". Swap this class out
for any other strategy (mean reversion, ML model, sentiment-based, etc.)
as long as it implements `decide(prices) -> Signal`.
"""

from dataclasses import dataclass
from enum import Enum
from typing import List


class Signal(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"


@dataclass
class StrategyDecision:
    signal: Signal
    reason: str


def simple_moving_average(prices: List[float], window: int) -> float:
    window = min(window, len(prices))
    return sum(prices[-window:]) / window


class SMACrossoverStrategy:
    """
    Classic trend-following strategy:
    - BUY when the short-term SMA crosses above the long-term SMA (golden cross)
    - SELL when the short-term SMA crosses below the long-term SMA (death cross)
    - HOLD otherwise
    """

    def __init__(self, short_window: int, long_window: int):
        if short_window >= long_window:
            raise ValueError("short_window must be less than long_window")
        self.short_window = short_window
        self.long_window = long_window

    def decide(self, prices: List[float]) -> StrategyDecision:
        if len(prices) < self.long_window + 1:
            return StrategyDecision(Signal.HOLD, "Insufficient history for both SMAs")

        short_now = simple_moving_average(prices, self.short_window)
        long_now = simple_moving_average(prices[:-1], self.long_window)
        short_prev = simple_moving_average(prices[:-1], self.short_window)
        long_prev = simple_moving_average(prices[:-2], self.long_window)

        crossed_up = short_prev <= long_prev and short_now > long_now
        crossed_down = short_prev >= long_prev and short_now < long_now

        if crossed_up:
            return StrategyDecision(Signal.BUY, "Golden cross: short SMA crossed above long SMA")
        if crossed_down:
            return StrategyDecision(Signal.SELL, "Death cross: short SMA crossed below long SMA")
        return StrategyDecision(Signal.HOLD, "No crossover detected")
