"""
Central configuration for the Autonomous Financial Decision Agent.
Tune these values to change agent behavior without touching core logic.
"""

# --- Simulation settings ---
SIMULATION_STEPS = 250          # number of trading days to simulate
STARTING_PRICE = 100.0          # initial asset price
STARTING_CASH = 10_000.0        # starting portfolio cash
RANDOM_SEED = 42                # set to None for non-deterministic runs

# --- Strategy settings (SMA crossover) ---
SHORT_WINDOW = 10               # short-term moving average window
LONG_WINDOW = 30                # long-term moving average window

# --- Risk management settings ---
MAX_POSITION_PCT = 0.5          # max % of portfolio value in a single asset
STOP_LOSS_PCT = 0.08            # sell if position drawdown exceeds this
MAX_DAILY_DRAWDOWN_PCT = 0.05   # halt trading for the day if breached
TRADE_SIZE_PCT = 0.2            # % of available cash/holdings used per trade

# --- Logging ---
LOG_FILE = "trade_log.csv"
VERBOSE = True
