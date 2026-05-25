import pandas as pd 
from strategies.strategy import Strategy
class BollingerBands_Strategy(Strategy):
    def __init__(self):
        pass

    def generate_signals(self,df:pd.DataFrame):
        close=df["Close"]
        upper=df["BB_Upper"]
        lower=df["BB_Lower"]

        buy=(close<lower) & (close.shift(1) >= lower.shift(1))
        sell=(close>upper) & (close.shift(1) <= upper.shift(1))

        signals=pd.Series(index=df.index,data=0)

        signals[buy]=1
        signals[sell]=-1

        return signals