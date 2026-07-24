"""
Risk Manager: the agent's "autonomy guardrails".

Every strategy signal passes through here before it can touch the
portfolio. This is what makes the agent safe to run unattended —
it enforces position sizing, stop-losses, and drawdown limits
regardless of what the strategy wants to do.
"""

from dataclasses import dataclass
from core.strategy import Signal, StrategyDecision
from core.portfolio import Portfolio


@dataclass
class RiskDecision:
    approved_signal: Signal
    cash_to_spend: float   # used for BUY
    quantity_to_sell: float  # used for SELL
    reason: str


class RiskManager:
    def __init__(self, max_position_pct: float, stop_loss_pct: float,
                 max_daily_drawdown_pct: float, trade_size_pct: float):
        self.max_position_pct = max_position_pct
        self.stop_loss_pct = stop_loss_pct
        self.max_daily_drawdown_pct = max_daily_drawdown_pct
        self.trade_size_pct = trade_size_pct
        self._day_start_value = None

    def start_of_day(self, portfolio_value: float):
        self._day_start_value = portfolio_value

    def evaluate(self, decision: StrategyDecision, portfolio: Portfolio, price: float) -> RiskDecision:
        total_value = portfolio.value(price)

        # 1. Hard override: stop-loss on existing position
        pnl_pct = portfolio.unrealized_pnl_pct(price)
        if portfolio.holdings > 0 and pnl_pct <= -self.stop_loss_pct:
            return RiskDecision(
                Signal.SELL, 0.0, portfolio.holdings,
                f"Stop-loss triggered ({pnl_pct:.2%} <= -{self.stop_loss_pct:.0%})"
            )

        # 2. Hard override: daily drawdown circuit breaker
        if self._day_start_value:
            drawdown = (total_value - self._day_start_value) / self._day_start_value
            if drawdown <= -self.max_daily_drawdown_pct:
                return RiskDecision(
                    Signal.HOLD, 0.0, 0.0,
                    f"Daily drawdown limit breached ({drawdown:.2%}) — trading halted for today"
                )

        # 3. BUY sizing, capped by max position concentration
        if decision.signal == Signal.BUY:
            current_position_value = portfolio.holdings * price
            max_allowed_position = total_value * self.max_position_pct
            headroom = max(0.0, max_allowed_position - current_position_value)
            desired_spend = portfolio.cash * self.trade_size_pct
            cash_to_spend = min(desired_spend, headroom, portfolio.cash)

            if cash_to_spend <= 0:
                return RiskDecision(Signal.HOLD, 0.0, 0.0,
                                     "BUY vetoed: position concentration limit reached")
            return RiskDecision(Signal.BUY, cash_to_spend, 0.0, decision.reason)

        # 4. SELL sizing
        if decision.signal == Signal.SELL:
            qty_to_sell = portfolio.holdings * self.trade_size_pct
            if qty_to_sell <= 0:
                return RiskDecision(Signal.HOLD, 0.0, 0.0, "SELL vetoed: no holdings to sell")
            return RiskDecision(Signal.SELL, 0.0, qty_to_sell, decision.reason)

        # 5. Default: pass through HOLD
        return RiskDecision(Signal.HOLD, 0.0, 0.0, decision.reason)
