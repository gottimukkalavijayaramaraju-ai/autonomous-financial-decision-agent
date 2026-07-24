# Autonomous Financial Decision Agent

A base project for an agent that autonomously observes market data, decides
on trading actions, applies risk controls, and executes trades on a
simulated portfolio — all in a decoupled, swappable architecture.

## Why this structure

The agent is split into four independent pieces so you can swap any one
of them out without touching the others:

```
financial_agent/
├── config.py              # all tunable parameters in one place
├── main.py                # entry point: wires everything together
├── data/
│   └── market_data.py     # price feed (simulated by default)
├── core/
│   ├── strategy.py        # decides WHAT it would do (BUY/SELL/HOLD)
│   ├── risk_manager.py    # decides IF/HOW MUCH it's allowed to do it
│   ├── portfolio.py       # tracks cash/holdings, executes trades
│   └── agent.py           # the loop that ties it all together
└── requirements.txt
```

**Strategy** never touches money — it just looks at prices and returns a
signal. **Risk Manager** is the safety layer: every signal passes through
position-sizing, stop-loss, and drawdown checks before it's allowed to
execute. **Portfolio** is pure bookkeeping. **Agent** runs the loop.

This separation is what makes the agent safe to extend — you can plug in
a much smarter strategy (ML model, LLM-based reasoning, multi-asset
allocation) without ever touching the risk guardrails.

## Quick start

```bash
python main.py
```

No dependencies required — the default run uses a simulated random-walk
price series (seeded, so results are reproducible). It prints each trade
as it happens, a final performance summary, and writes a full step-by-step
log to `trade_log.csv`.

## What's included out of the box

- **Strategy**: SMA crossover (golden cross / death cross) — a classic,
  easy-to-reason-about trend-following signal.
- **Risk management**: max position concentration, per-position stop-loss,
  and a daily drawdown circuit breaker.
- **Portfolio**: cash/holdings tracking, weighted-average cost basis,
  full trade history.
- **Data**: seeded random-walk simulator; a `fetch_real_data()` stub in
  `data/market_data.py` shows where to plug in `yfinance` for real data.

## Extending it

- **New strategy**: implement a class with `decide(prices) -> StrategyDecision`
  in `core/strategy.py` and swap it in `main.py`.
- **New risk rules**: add checks inside `RiskManager.evaluate()` — e.g.
  volatility-based sizing, max trades/day, correlation limits.
- **Real data**: call `fetch_real_data(ticker)` from `data/market_data.py`
  instead of `SimulatedMarketData` (requires `pip install yfinance`).
- **Multiple assets**: the current `Portfolio` is single-asset; to go
  multi-asset, key `holdings` and `_entry_price` by ticker.
- **LLM-based decisions**: replace `SMACrossoverStrategy` with a class
  that prompts an LLM with recent price/news context and parses a
  BUY/SELL/HOLD signal from the response — the risk manager still gates
  it the same way.

## Important note

This is a simulation/education scaffold, not a production trading system.
It doesn't connect to a broker, doesn't handle slippage/fees/taxes, and
its risk controls are basic. Treat it as a starting point for experimentation,
not financial advice or a ready-to-deploy trading bot.
