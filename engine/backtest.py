
import pandas as pd
import matplotlib.pyplot as plt
import json

from portfolio.portfolio import Portfolio
from strategies.SMA_strategy import SMA_Strategy
from strategies.MACD_strategy import MACD_Strategy
from strategies.RSI_strategy import RSI_Strategy
from strategies.Bollinger_strategy import BollingerBands_Strategy
from reports.metrics import Reporting

from reports.metrics import Reporting


class Backtest():

    def __init__(self, strategy, df, initial_cash):

        self.strategy = strategy
        self.df = df
        self.initial_cash = initial_cash

        self.portfolio = Portfolio(cash=initial_cash)

    def run(self):

        signals = self.strategy.generate_signals(self.df)

        self.df["Signals"] = signals

        pending_order = 0

        for index, row in self.df.iterrows():

            signal = row["Signals"]
            close = row["Close"]
            date = row["Date"]

            if pending_order == 1 and self.portfolio.position == 0:

                self.portfolio.buy(
                    price=close,
                    date=date
                )

            elif pending_order == -1 and self.portfolio.position == 1:

                self.portfolio.sell(
                    price=close,
                    date=date
                )

            pending_order = signal

            self.portfolio.update_equity(
                price=close,
                date=date
            )

        final_value = self.portfolio.final_value(
            current_price=self.df.iloc[-1]["Close"]
        )

        trades_df = pd.DataFrame(self.portfolio.trades)

        equity_curve = self.portfolio.equity_curve

        years = len(self.df) / 252

        reporter = Reporting( initial_cash=self.initial_cash, final_value=final_value, trades=self.portfolio.trades, equity_curve=self.portfolio.equity_curve, years=years )

        results = reporter.generate_report()

        return results,equity_curve,trades_df



if __name__ == "__main__":
    symbols=["BTC-USD"]
    all_results = {}
    for symbol in symbols:
        df = pd.read_csv(f"data/processed/{symbol}_processed.csv")
        for strategy in [SMA_Strategy(), MACD_Strategy(), RSI_Strategy(), BollingerBands_Strategy()]:
            engine = Backtest(strategy, df, 10000)
            results,equity_curve,trades_df = engine.run()
            strategy_name = strategy.__class__.__name__
            all_results[strategy_name] = results
            print(f"\n========== BACKTEST RESULTS FOR {symbol} ==========\n")
            print(f"Strategy: {strategy.__class__.__name__}\n")
            for key, value in results.items():
                if key not in ["Trades", "Equity Curve"]:
                    print(f"{key}: {value}")


            plt.plot([x["date"] for x in equity_curve], [x["equity"] for x in equity_curve])
            plt.title(f"Equity Curve - {strategy.__class__.__name__}")
            plt.xlabel("Date")
            plt.ylabel("Equity")
            plt.savefig(f"reports/equity_curves/{symbol}_{strategy_name}_equity_curve.png")
            plt.clf()
    best_strategy = max( all_results, key=lambda x: all_results[x]["Sharpe Ratio"] )
    print("\n========== BEST STRATEGY ==========\n") 
    print( f"{best_strategy}" ) 
    print( f"Sharpe Ratio: " f"{all_results[best_strategy]['Sharpe Ratio']}")