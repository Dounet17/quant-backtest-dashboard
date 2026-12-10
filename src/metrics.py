import numpy as np
import pandas as pd


def compute_metrics(returns: pd.Series, equity_curve: pd.Series) -> dict:
    #Calcule le rendement total, le ratio de Sharpe annualisé et le Max Drawdown.
    total_return = (equity_curve.iloc[-1] - 1.0) * 100

    std = returns.std()
    sharpe_ratio = (returns.mean() / std) * np.sqrt(252) if std != 0 else 0.0

    rolling_max = equity_curve.cummax()
    drawdown = (equity_curve - rolling_max) / rolling_max
    max_drawdown = drawdown.min() * 100

    return {
        "total_return_pct": round(float(total_return), 2),
        "sharpe_ratio": round(float(sharpe_ratio), 2),
        "max_drawdown_pct": round(float(max_drawdown), 2),
    }