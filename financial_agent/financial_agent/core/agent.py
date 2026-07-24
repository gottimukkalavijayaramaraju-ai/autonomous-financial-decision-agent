"""
FinancialAgent: orchestrates the autonomous decision loop.

Each step: observe price -> generate strategy signal -> validate/size via
risk manager -> execute on portfolio -> log the outcome. This is the only
module that "acts" — strategy and risk manager just advise.
"""

from typing import List, Dict
from core.strategy import SMACrossoverStrategy, Signal
from core.risk_manager import RiskManager
from core.portfolio import Portfolio


class FinancialAgent:
    def __init__(self, portfolio: Portfolio, strategy: SMACrossoverStrategy,
                 risk_manager: RiskManager, verbose: bool = True):
        self.portfolio = portfolio
        self.strategy = strategy
        self.risk_manager = risk_manager
        self.verbose = verbose
        self.history: List[Dict] = []

    def run(self, prices: List[float]) -> List[Dict]:
        for step, price in enumerate(prices):
            # Reset the daily drawdown baseline each step (treat each
            # step as a new "day" in this simplified simulation).
            self.risk_manager.start_of_day(self.portfolio.value(price))

            observed_window = prices[: step + 1]
            decision = self.strategy.decide(observed_window)
            risk_decision = self.risk_manager.evaluate(decision, self.portfolio, price)

            self._execute(step, price, risk_decision)

            record = {
                "step": step,
                "price": round(price, 4),
                "strategy_signal": decision.signal.value,
                "final_action": risk_decision.approved_signal.value,
                "reason": risk_decision.reason,
                **self.portfolio.summary(price),
            }
            self.history.append(record)

            if self.verbose and risk_decision.approved_signal != Signal.HOLD:
                print(f"[step {step:>3}] price={price:8.2f} "
                      f"action={risk_decision.approved_signal.value:<4} "
                      f"reason='{risk_decision.reason}' "
                      f"total_value={self.portfolio.value(price):,.2f}")

        return self.history

    def _execute(self, step: int, price: float, risk_decision):
        if risk_decision.approved_signal == Signal.BUY:
            self.portfolio.buy(step, price, risk_decision.cash_to_spend)
        elif risk_decision.approved_signal == Signal.SELL:
            self.portfolio.sell(step, price, risk_decision.quantity_to_sell)
        # HOLD -> no-op
