import pandas as pd
from strategies.strategy import Strategy
class SMA_Strategy(Strategy):
    def __init__(self):
        pass

    def generate_signals(self,df:pd.DataFrame):
        sma_short=df["SMA_20"]
        sma_long=df["SMA_50"]

        signals=pd.Series(index=df.index,data=0)

        sell= (sma_long>sma_short) & (sma_short.shift(1)>=sma_long.shift(1))
        buy= (sma_short>sma_long) & (sma_short.shift(1)<=sma_long.shift(1))
            
        signals[buy]=1
        signals[sell]=-1

        return signals