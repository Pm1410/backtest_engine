
import pandas as pd
import numpy as np


def indicators(symbol):

    # Load data
    df = pd.read_csv(f"data/raw/{symbol}_dataset.csv")

    # Fix multi-index columns if needed
    df.columns = df.columns.get_level_values(0)

    # SMA
    df["SMA_20"] = df["Close"].rolling(window=20).mean()
    df["SMA_50"] = df["Close"].rolling(window=50).mean()
    df["SMA_200"] = df["Close"].rolling(window=200).mean()

    # EMA
    df["EMA_12"] = df["Close"].ewm(span=12, adjust=False).mean()
    df["EMA_20"] = df["Close"].ewm(span=20, adjust=False).mean()
    df["EMA_26"] = df["Close"].ewm(span=26, adjust=False).mean()

    
    # MACD
    df["MACD_Line"] = (df["EMA_12"] - df["EMA_26"])

    df["Signal_Line"] = (df["MACD_Line"].ewm(span=9, adjust=False).mean())

    df["MACD_Histogram"] = (df["MACD_Line"] - df["Signal_Line"])

    
    # RSI
    delta = df["Close"].diff()

    gain = np.where(delta > 0, delta, 0)

    loss = np.where(delta < 0, -delta, 0)

    gain = pd.Series(gain).rolling(14).mean()

    loss = pd.Series(loss).rolling(14).mean()

    rs = gain / loss

    df["RSI"] = 100 - (100 / (1 + rs))

    
    # Bollinger Bands
    rolling_std = (df["Close"].rolling(window=20).std())

    df["BB_Upper"] = (df["SMA_20"]+ (2 * rolling_std))

    df["BB_Lower"] = (df["SMA_20"] - (2 * rolling_std))

 
    # ATR (Average True Range)
    high_low = df["High"] - df["Low"]

    high_close = np.abs(df["High"] - df["Close"].shift())

    low_close = np.abs(df["Low"] - df["Close"].shift())

    true_range = pd.concat([high_low, high_close, low_close],axis=1).max(axis=1)

    df["ATR"] = (true_range.rolling(window=14).mean())

 
    # Volume Indicators
    df["Volume_SMA_20"] = (df["Volume"].rolling(window=20).mean())

 
    # Cleanup
    df.dropna(inplace=True)

    # Save processed dataset
    df.to_csv(f"data/processed/{symbol}_processed.csv",index=False)

    return df

if __name__ == "__main__":
    indicators("BTC-USD")