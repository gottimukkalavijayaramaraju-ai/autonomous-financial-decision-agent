"""
Market data provider.

Ships with a deterministic random-walk simulator so the project runs
out of the box with no API keys or internet access. Swap in
`fetch_real_data()` (e.g. via yfinance) for live/historical data
without changing any other module — both return the same shape:
a list of float closing prices.
"""

import random
from typing import List, Optional


class SimulatedMarketData:
    """Generates a synthetic price series using a random walk with drift."""

    def __init__(self, start_price: float, steps: int, seed: Optional[int] = None,
                 drift: float = 0.0002, volatility: float = 0.01):
        self.start_price = start_price
        self.steps = steps
        self.drift = drift
        self.volatility = volatility
        self._rng = random.Random(seed)

    def generate(self) -> List[float]:
        prices = [self.start_price]
        for _ in range(self.steps - 1):
            shock = self._rng.gauss(self.drift, self.volatility)
            new_price = max(0.01, prices[-1] * (1 + shock))
            prices.append(new_price)
        return prices


def fetch_real_data(ticker: str, period: str = "1y") -> List[float]:
    """
    Optional real-data hook. Requires `pip install yfinance`.
    Not called by default — plug this into main.py if you want live data.
    """
    import yfinance as yf  # local import so it's not a hard dependency

    df = yf.Ticker(ticker).history(period=period)
    if df.empty:
        raise ValueError(f"No data returned for ticker '{ticker}'")
    return df["Close"].tolist()
