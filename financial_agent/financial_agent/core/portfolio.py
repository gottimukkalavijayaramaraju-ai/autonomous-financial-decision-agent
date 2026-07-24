"""
Portfolio: tracks cash, asset holdings, and executes trades.
Pure bookkeeping — contains no decision-making logic.
"""

from dataclasses import dataclass, field
from typing import List, Dict


@dataclass
class Trade:
    step: int
    action: str          # "BUY" | "SELL"
    price: float
    quantity: float
    cash_after: float
    holdings_after: float


@dataclass
class Portfolio:
    cash: float
    holdings: float = 0.0
    trade_history: List[Trade] = field(default_factory=list)
    _entry_price: float = 0.0  # avg price of current open position, for stop-loss checks

    def value(self, price: float) -> float:
        return self.cash + self.holdings * price

    def buy(self, step: int, price: float, cash_to_spend: float):
        cash_to_spend = min(cash_to_spend, self.cash)
        if cash_to_spend <= 0:
            return
        qty = cash_to_spend / price
        # update weighted average entry price
        total_cost = self._entry_price * self.holdings + cash_to_spend
        self.holdings += qty
        self.cash -= cash_to_spend
        self._entry_price = total_cost / self.holdings if self.holdings > 0 else 0.0
        self.trade_history.append(
            Trade(step, "BUY", price, qty, self.cash, self.holdings)
        )

    def sell(self, step: int, price: float, quantity: float):
        quantity = min(quantity, self.holdings)
        if quantity <= 0:
            return
        proceeds = quantity * price
        self.holdings -= quantity
        self.cash += proceeds
        if self.holdings <= 1e-9:
            self._entry_price = 0.0
        self.trade_history.append(
            Trade(step, "SELL", price, quantity, self.cash, self.holdings)
        )

    def unrealized_pnl_pct(self, price: float) -> float:
        if self.holdings <= 0 or self._entry_price <= 0:
            return 0.0
        return (price - self._entry_price) / self._entry_price

    def summary(self, price: float) -> Dict:
        return {
            "cash": round(self.cash, 2),
            "holdings": round(self.holdings, 4),
            "asset_value": round(self.holdings * price, 2),
            "total_value": round(self.value(price), 2),
            "num_trades": len(self.trade_history),
        }
