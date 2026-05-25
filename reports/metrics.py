
import pandas as pd
import numpy as np


class Reporting:

    def __init__(self,initial_cash,final_value,trades,equity_curve,years):

        self.initial_cash = initial_cash
        self.final_value = final_value

        self.trades_df = pd.DataFrame(trades)

        self.equity_curve = equity_curve

        self.years = years

       # PERFORMANCE METRICS
   
    def total_return(self):
        return ((self.final_value - self.initial_cash)/ self.initial_cash) * 100

    def annualized_return(self):

        total_return = (self.final_value / self.initial_cash)

        annual = ((total_return ** (1 / self.years)) - 1) * 100

        return annual

    def win_rate(self):

        if len(self.trades_df) == 0:
            return 0

        win = self.trades_df[self.trades_df["pnl"] > 0]

        return (len(win) / len(self.trades_df)) * 100

    def max_drawdown(self):

        equity = pd.Series([x["equity"] for x in self.equity_curve])

        max_roll = equity.cummax()

        drawdown = ((equity - max_roll) / max_roll)

        return drawdown.min() * 100

    def sharpe(self):

        equity = pd.Series([x["equity"] for x in self.equity_curve])

        returns = equity.pct_change().dropna()

        if returns.std() == 0:
            return 0

        sharpe = (returns.mean() / returns.std()) * np.sqrt(252)

        return sharpe

    def sortino(self):

        equity = pd.Series([x["equity"] for x in self.equity_curve])

        returns = equity.pct_change().dropna()

        downside = returns[returns < 0].std()

        if downside == 0:
            return 0

        return (returns.mean() / downside) * np.sqrt(252)

    def avg_win_loss(self):

        if len(self.trades_df) == 0:
            return 0, 0

        wins = self.trades_df[self.trades_df["pnl"] > 0]["pnl"].mean()

        losses = self.trades_df[self.trades_df["pnl"] < 0]["pnl"].mean()

        wins = 0 if pd.isna(wins) else wins
        losses = 0 if pd.isna(losses) else losses

        return round(wins, 2), round(losses, 2)

       # FINAL REPORT
   
    def generate_report(self):

        avg_win, avg_loss = self.avg_win_loss()

        report = {

            "Initial Cash":
                round(self.initial_cash, 2),

            "Final Portfolio Value":
                round(self.final_value, 2),

            "Total Return %":
                round(self.total_return(), 2),

            "Annualized Return %":
                round(self.annualized_return(), 2),

            "Win Rate %":
                round(self.win_rate(), 2),

            "Max Drawdown %":
                round(self.max_drawdown(), 2),

            "Sharpe Ratio":
                round(self.sharpe(), 2),

            "Sortino Ratio":
                round(self.sortino(), 2),

            "Average Winning Trade":
                avg_win,

            "Average Losing Trade":
                avg_loss,

            "Total Trades":
                len(self.trades_df)
        }

        return report

