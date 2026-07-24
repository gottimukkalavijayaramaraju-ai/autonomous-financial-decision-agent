"""
Entry point for the Autonomous Financial Decision Agent.

Run with:  python main.py

This wires together the market data feed, strategy, risk manager,
and portfolio into a single agent, runs it over a simulated price
series, prints a summary, and writes a full trade log to CSV.
"""

import csv
import config
from data.market_data import SimulatedMarketData
from core.strategy import SMACrossoverStrategy
from core.risk_manager import RiskManager
from core.portfolio import Portfolio
from core.agent import FinancialAgent


def build_agent() -> FinancialAgent:
    portfolio = Portfolio(cash=config.STARTING_CASH)

    strategy = SMACrossoverStrategy(
        short_window=config.SHORT_WINDOW,
        long_window=config.LONG_WINDOW,
    )

    risk_manager = RiskManager(
        max_position_pct=config.MAX_POSITION_PCT,
        stop_loss_pct=config.STOP_LOSS_PCT,
        max_daily_drawdown_pct=config.MAX_DAILY_DRAWDOWN_PCT,
        trade_size_pct=config.TRADE_SIZE_PCT,
    )

    return FinancialAgent(portfolio, strategy, risk_manager, verbose=config.VERBOSE)


def write_log(history, path: str):
    if not history:
        return
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(history[0].keys()))
        writer.writeheader()
        writer.writerows(history)


def main():
    market = SimulatedMarketData(
        start_price=config.STARTING_PRICE,
        steps=config.SIMULATION_STEPS,
        seed=config.RANDOM_SEED,
    )
    prices = market.generate()

    agent = build_agent()
    history = agent.run(prices)

    final_price = prices[-1]
    summary = agent.portfolio.summary(final_price)
    starting_value = config.STARTING_CASH
    total_return_pct = (summary["total_value"] - starting_value) / starting_value

    print("\n" + "=" * 50)
    print("SIMULATION COMPLETE")
    print("=" * 50)
    print(f"Steps simulated:     {config.SIMULATION_STEPS}")
    print(f"Starting value:      ${starting_value:,.2f}")
    print(f"Final asset price:   ${final_price:,.2f}")
    print(f"Final portfolio:     ${summary['total_value']:,.2f}")
    print(f"Total return:        {total_return_pct:.2%}")
    print(f"Total trades made:   {summary['num_trades']}")

    write_log(history, config.LOG_FILE)
    print(f"\nFull trade log written to {config.LOG_FILE}")


if __name__ == "__main__":
    main()
