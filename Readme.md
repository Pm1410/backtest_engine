# Backtesting Engine

A modular, object-oriented backtesting framework built in Python. Supports pluggable trading strategies, realistic transaction simulation with fees and slippage, and a full performance reporting suite.

Built on BTC-USD data (2020–2026) using [yfinance](https://github.com/ranaroussi/yfinance).

---

## Architecture

```
backtest/
│
├── data/
│   ├── raw/                        # Raw OHLCV CSVs from yfinance
│   └── processed/                  # Indicator-enriched CSVs
│
├── dataloader/
│   ├── dataloader.py               # Fetches data via yfinance
│   └── indicators.py               # Computes all technical indicators
│
├── strategies/
│   ├── strategy.py                 # Abstract base class
│   ├── SMA_strategy.py             # SMA 20/50 crossover
│   ├── RSI_strategy.py             # RSI oversold/overbought
│   ├── MACD_strategy.py            # MACD signal line crossover
│   └── Bollinger_strategy.py       # Bollinger Band breakout
│
├── portfolio/
│   └── portfolio.py                # Tracks cash, positions, trades, equity
│
├── reports/
│   ├── metrics.py                  # Reporting class — all metrics + chart
│   └── equity_curves/              # Saved equity curve PNGs
│
└── engine/
    └── backtest.py                  # Backtest engine — orchestrates everything
```

### Data flow

```
yfinance / CSV
     │
     ▼
 DataLoader ──► Indicators ──► processed CSV
                                     │
                                     ▼
                              Strategy.generate_signals(df)
                                     │
                              1 / -1 / 0 signals
                                     │
                                     ▼
                            Backtest engine (bar-by-bar loop)
                               │                │
                               ▼                ▼
                           Portfolio         Reporting
                      (cash, trades,     (metrics + equity
                       equity curve)          curve)
```

---

## Strategies

| Strategy | Buy signal | Sell signal |
|---|---|---|
| SMA crossover | SMA 20 crosses above SMA 50 | SMA 20 crosses below SMA 50 |
| RSI | RSI drops below 30 (oversold) | RSI rises above 70 (overbought) |
| MACD | MACD line crosses above signal line | MACD line crosses below signal line |
| Bollinger Bands | Close crosses below lower band | Close crosses above upper band |

All strategies inherit from the abstract `Strategy` base class and implement a single method:

```python
def generate_signals(self, df: pd.DataFrame) -> pd.Series:
    # returns Series of 1 (buy), -1 (sell), 0 (hold)
```

Adding a new strategy means subclassing `Strategy` and implementing `generate_signals`. Nothing else in the codebase needs to change.

---

## Metrics

Results across all four strategies on BTC-USD (2020–2026, $10,000 initial capital):

| Metric | SMA | RSI | MACD | Bollinger |
|---|---|---|---|---|
| Total Return % | 434.97 | -19.23 | 244.84 | 7.43 |
| Annualized Return % | 22.87 | -2.59 | 16.42 | 0.88 |
| Sharpe Ratio | 0.76 | 0.1 | 0.62 | 0.19 |
| Sortino Ratio | 0.84 | 0.09 | 0.65 | 0.16 |
| Max Drawdown % | -55.63 | -63.27 | -66.47 | -58.33 |
| Win Rate % | 43.48 | 68.18 | 43.06 | 61.9 |
| Avg Winning Trade ($) | 9657.32 | 791.17 | 3727.44 | 934.9 |
| Avg Losing Trade ($) | -4082.78 | -1665.44 | -2196.87 | -1224.36 |
| Total Trades | 23 | 22 | 72 | 21 |

> Run `python backtest.py` to populate this table with live results.

---

## Equity Curves

Equity curves are saved automatically to `reports/equity_curves/` after each run.

| SMA Strategy | RSI Strategy |
|---|---|
| ![SMA Equity Curve](reports/equity_curves/BTC-USD_SMA_Strategy_equity_curve.png) | ![RSI Equity Curve](reports/equity_curves/BTC-USD_RSI_Strategy_equity_curve.png) |

| MACD Strategy | Bollinger Bands Strategy |
|---|---|
| ![MACD Equity Curve](reports/equity_curves/BTC-USD_MACD_Strategy_equity_curve.png) | ![Bollinger Equity Curve](reports/equity_curves/BTC-USD_BollingerBands_Strategy_equity_curve.png) |

---

## Transaction Simulation

**Fees:** 0.1% deducted on both buy and sell.

**Slippage:** Random uniform spread of 0.01%–0.05% added to buy price and subtracted from sell price on every trade, simulating real market impact.

**Pending order execution:** A signal generated at bar close is executed at the *next* bar's open price — this is how lookahead bias is avoided (see FAQ below).

---

## Setup

```bash
git clone https://github.com/Pm1410/backtest-engine
cd backtest
pip install -r requirements.txt
```

**requirements.txt**
```
pandas
numpy
matplotlib
yfinance
```

### Fetch and process data

```bash
python dataloader/dataloader.py       # downloads raw OHLCV to data/raw/
python dataloader/indicators.py       # computes indicators, saves to data/processed/
```

### Run backtest

```bash
python backtest.py
```

This runs all four strategies on BTC-USD, prints results to the console, saves equity curve charts, and prints the best strategy by Sharpe ratio.

---

## How to Add a New Strategy

1. Create a new file in `strategies/`, e.g. `strategies/MyStrategy.py`
2. Subclass `Strategy` and implement `generate_signals`:

```python
from strategies.strategy import Strategy
import pandas as pd

class MyStrategy(Strategy):
    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        signals = pd.Series(index=df.index, data=0)
        # your logic here — set signals to 1 (buy) or -1 (sell)
        return signals
```

3. Import and add it to the strategy list in `backtest.py`:

```python
from strategies.MyStrategy import MyStrategy

for strategy in [SMA_Strategy(), RSI_Strategy(), MACD_Strategy(), BollingerBands_Strategy(), MyStrategy()]:
    ...
```

That's it. No other files need to change.

---

## Metrics — Formulas

Every metric is implemented from scratch without any financial library.

**Total return**
```
(final_value - initial_cash) / initial_cash × 100
```

**Annualized return (CAGR)**
```
(final_value / initial_cash) ^ (1 / years) - 1
```

**Sharpe ratio**
```
mean(daily_returns) / std(daily_returns) × √252
```

**Sortino ratio**
```
mean(daily_returns) / std(negative_daily_returns only) × √252
```

**Maximum drawdown**
```
min((equity - rolling_peak) / rolling_peak) × 100
```

**Win rate**
```
trades_with_positive_pnl / total_trades × 100
```

---

## FAQ

**What is lookahead bias and how did you avoid it?**

Lookahead bias occurs when a signal generated at bar *N* uses information that only becomes available *after* bar *N* — for example, using today's close price to decide whether to buy, then "buying" at today's open. This inflates backtest performance artificially.

This engine avoids it with a pending order system: a signal generated at bar *N*'s close is stored as `pending_order` and only executed at bar *N+1*'s close price. The signal never acts on the same bar that generated it.

**How did you handle transaction costs?**

Two layers. A fixed fee of 0.1% is deducted on both the buy side (from available cash) and the sell side (from trade value). On top of that, random uniform slippage between 0.01% and 0.05% is applied as a price penalty — price is marked up on buys and marked down on sells. Both are tracked per trade in the portfolio.

**How would you add a new strategy?**

Subclass `Strategy`, implement `generate_signals(df)` returning a Series of 1/0/-1, and pass an instance to `Backtest`. See "How to Add a New Strategy" above.

**Why BTC-USD?**

Bitcoin trades 365 days a year with no market close, making it a clean dataset for backtesting without gaps from weekends or holidays. The 2020–2026 window includes a full bull-bear-bull cycle, which stress-tests strategies across different market regimes.

---

## What I Learned

- **OOP system design** — separating concerns cleanly so strategies, portfolio logic, and reporting are independently testable
- **Financial math** — implementing every formula from first principles: CAGR, Sharpe, Sortino, maximum drawdown
- **Lookahead bias** — why it matters and exactly where in the bar loop it sneaks in
- **Modular architecture** — the strategy pattern makes the engine extensible with zero modification to core logic