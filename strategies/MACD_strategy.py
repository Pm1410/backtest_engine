import pandas as pd
from strategies.strategy import Strategy
class MACD_Strategy(Strategy):
    def __init__(self):
        pass

    def generate_signals(self,df:pd.DataFrame):

        macd=df["MACD_Line"]
        signal=df["Signal_Line"]

        buy = (macd>signal) & (macd.shift(1) <= signal.shift(1))
        sell = (macd<signal) & (macd.shift(1) >= signal.shift(1))

        signals=pd.Series(index=df.index,data=0)

        signals[buy]=1
        signals[sell]=-1

        return signals
    
