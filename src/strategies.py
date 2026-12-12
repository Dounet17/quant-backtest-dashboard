import numpy as np
import pandas as pd


def _apply_returns_and_fees(data: pd.DataFrame, fee_pct: float = 0.1) -> pd.DataFrame:
    """Calcule les rendements nets de frais et la courbe de capital."""
    data["Position"] = data["Signal"].shift(1).fillna(0.0)
    data["Market_Return"] = data["Close"].pct_change().fillna(0.0)

    # Détecte chaque changement de position (achat ou vente) pour appliquer les frais
    trades = data["Position"].diff().abs().fillna(0.0)
    fees = trades * (fee_pct / 100.0)

    data["Strategy_Return"] = (data["Position"] * data["Market_Return"]) - fees
    data["Market_Equity"] = (1 + data["Market_Return"]).cumprod()
    data["Strategy_Equity"] = (1 + data["Strategy_Return"]).cumprod()
    return data


def sma_crossover_strategy(
    df: pd.DataFrame, short_window: int = 20, long_window: int = 50, fee_pct: float = 0.1
) -> pd.DataFrame:
    """Stratégie de suivi de tendance par croisement de moyennes mobiles."""
    data = df.copy()
    data["SMA_Short"] = data["Close"].rolling(window=short_window).mean()
    data["SMA_Long"] = data["Close"].rolling(window=long_window).mean()
    data["Signal"] = np.where(data["SMA_Short"] > data["SMA_Long"], 1.0, 0.0)
    return _apply_returns_and_fees(data, fee_pct)


def rsi_strategy(
    df: pd.DataFrame, window: int = 14, lower: int = 30, upper: int = 70, fee_pct: float = 0.1
) -> pd.DataFrame:
    """Stratégie de retour à la moyenne basée sur le RSI."""
    data = df.copy()
    delta = data["Close"].diff()
    gain = delta.clip(lower=0).rolling(window=window).mean()
    loss = (-delta.clip(upper=0)).rolling(window=window).mean()

    rs = gain / loss.replace(0, np.nan)
    data["RSI"] = 100 - (100 / (1 + rs))

    # Achat en zone de survente (< lower), vente en zone de surachat (> upper)
    signal = np.nan
    signals = []
    current = 0.0
    for rsi_val in data["RSI"]:
        if rsi_val < lower:
            current = 1.0
        elif rsi_val > upper:
            current = 0.0
        signals.append(current)

    data["Signal"] = signals
    return _apply_returns_and_fees(data, fee_pct)