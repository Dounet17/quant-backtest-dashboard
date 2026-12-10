import pandas as pd
import yfinance as yf


def fetch_stock_data(ticker: str, period: str = "2y") -> pd.DataFrame:
    # Telecharge des donnees historiques OHLCV depuis Yahoo Finance
    df = yf.download(ticker, period=period, progress=False, auto_adjust=True)
    if df.empty:
        raise ValueError(f"Aucune donnée trouvée pour le ticker '{ticker}'.")
    # Aplati les colonnes si yfinance renvoie un MultiIndex
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    return df[["Open", "High", "Low", "Close", "Volume"]].dropna()