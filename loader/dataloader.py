import yfinance as yf 


def fetch_data(symbol="BTC-USD",start="2020-01-01",end="2026-03-01"):
    try:
        df = yf.download(
        symbol,
        start,
        end
        )
    except KeyError as e:
        print(e)
        return 

    df.columns=df.columns.get_level_values(0)

    df.dropna(inplace=True)
    df.to_csv(f"data/raw/{symbol}_dataset.csv")


if __name__ == "__main__":
    fetch_data()