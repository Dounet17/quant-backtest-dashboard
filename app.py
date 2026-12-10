import plotly.graph_objects as go
import streamlit as st
from src.data import fetch_stock_data
from src.metrics import compute_metrics
from src.strategies import sma_crossover_strategy

st.set_page_config(page_title="Backtest Dashboard", layout="wide")
st.title("Tableau de bord de Backtesting Quantitatif")

with st.sidebar:
    st.header("Paramètres")
    choix = st.selectbox(
        "Actif boursier",
        ["SPY (S&P 500)", "NVDA (Nvidia)", "AAPL (Apple)", "MC.PA (LVMH)", "BTC-USD (Bitcoin)", "Autre (saisie libre)"]
    )

    if choix == "Autre (saisie libre)":
        ticker = st.text_input("Entre un ticker Yahoo Finance", value="MSFT").upper().strip()
    else:
        ticker = choix.split(" ")[0]
        
    period = st.selectbox("Période", ["1y", "2y", "5y", "10y"], index=1)
    short_win = st.slider("Moyenne mobile courte (jours)", 5, 50, 20)
    long_win = st.slider("Moyenne mobile longue (jours)", 20, 200, 50)

if short_win >= long_win:
    st.warning("La moyenne mobile courte doit être inférieure à la longue.")
    st.stop()

try:
    raw_df = fetch_stock_data(ticker, period)
    df = sma_crossover_strategy(raw_df, short_win, long_win)

    strat_metrics = compute_metrics(df["Strategy_Return"], df["Strategy_Equity"])
    market_metrics = compute_metrics(df["Market_Return"], df["Market_Equity"])

    col1, col2, col3 = st.columns(3)
    col1.metric(
        "Rendement Stratégie",
        f"{strat_metrics['total_return_pct']} %",
        f"{round(strat_metrics['total_return_pct'] - market_metrics['total_return_pct'], 2)} % vs Marché",
    )
    col2.metric("Ratio de Sharpe", strat_metrics["sharpe_ratio"])
    col3.metric("Max Drawdown", f"{strat_metrics['max_drawdown_pct']} %")

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df.index, y=df["Strategy_Equity"], name="Stratégie SMA", line=dict(width=2)))
    fig.add_trace(go.Scatter(x=df.index, y=df["Market_Equity"], name="Buy & Hold (Marché)", line=dict(dash="dash")))
    fig.update_layout(title=f"Performance cumulée : {ticker}", yaxis_title="Capital normalisé (base 1)", template="plotly_dark")
    st.plotly_chart(fig, use_container_width=True)

except Exception as e:
    st.error(f"Erreur : {e}")