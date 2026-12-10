import pandas as pd
from src.metrics import compute_metrics


def test_compute_metrics_positive_growth():
    returns = pd.Series([0.0, 0.10, 0.10])
    equity = (1 + returns).cumprod()  # Passe de 1.0 à 1.21 (+21 %)

    res = compute_metrics(returns, equity)

    assert res["total_return_pct"] == 21.0
    assert res["max_drawdown_pct"] == 0.0
    assert res["sharpe_ratio"] > 0