import pandas as pd
from strategies.strategy import Strategy
class RSI_Strategy(Strategy):
    def __init__(self,oversold=30,overbought=70):
        self.oversold=oversold
        self.overbought=overbought

    def generate_signals(self,df:pd.DataFrame):
        rsi=df["RSI"]

        buy=(rsi < self.oversold) & (rsi.shift(1) >= self.oversold)
        sell=(rsi > self.overbought) & (rsi.shift(1) <= self.overbought)

        signals=pd.Series(index=df.index,data=0)

        signals[buy]=1
        signals[sell]=-1

        return signals