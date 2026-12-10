import numpy as np
import pandas as pd


def sma_crossover_strategy(
    df: pd.DataFrame, short_window: int = 20, long_window: int = 50
) -> pd.DataFrame:
    #Génère signaux achat/vente et rendements de stratégie SMA.
    data = df.copy()
    data["SMA_Short"] = data["Close"].rolling(window=short_window).mean()
    data["SMA_Long"] = data["Close"].rolling(window=long_window).mean()

    data["Signal"] = np.where(data["SMA_Short"] > data["SMA_Long"], 1.0, 0.0)
    data["Position"] = data["Signal"].shift(1).fillna(0.0)

    data["Market_Return"] = data["Close"].pct_change().fillna(0.0)
    data["Strategy_Return"] = data["Position"] * data["Market_Return"]

    data["Market_Equity"] = (1 + data["Market_Return"]).cumprod()
    data["Strategy_Equity"] = (1 + data["Strategy_Return"]).cumprod()
    return data