import plotly.graph_objects as go
import streamlit as st
from src.data import fetch_stock_data
from src.metrics import compute_metrics
from src.strategies import rsi_strategy, sma_crossover_strategy

st.set_page_config(page_title="Backtest Dashboard", layout="wide")
st.title("Tableau de bord de Backtesting Quantitatif")

with st.sidebar:
    st.header("1. Actif & Période")
    choix = st.selectbox(
        "Actif boursier",
        ["SPY (S&P 500)", "NVDA (Nvidia)", "AAPL (Apple)", "MC.PA (LVMH)", "BTC-USD (Bitcoin)", "Autre (saisie libre)"],
    )
    ticker = (
        st.text_input("Ticker Yahoo Finance", value="MSFT").upper().strip()
        if choix == "Autre (saisie libre)"
        else choix.split(" ")[0]
    )
    period = st.selectbox("Période", ["1y", "2y", "5y", "10y"], index=1)
    fee_pct = st.slider("Frais par transaction (%)", 0.0, 0.5, 0.1, step=0.05)

    st.header("2. Stratégie")
    strategy_name = st.radio("Modèle", ["SMA Crossover (Tendance)", "RSI (Retour à la moyenne)"])

    if strategy_name == "SMA Crossover (Tendance)":
        short_win = st.slider("Moyenne courte (jours)", 5, 50, 20)
        long_win = st.slider("Moyenne longue (jours)", 20, 200, 50)
        if short_win >= long_win:
            st.warning("La moyenne courte doit être inférieure à la longue.")
            st.stop()
    else:
        rsi_win = st.slider("Fenêtre RSI (jours)", 5, 30, 14)
        rsi_low = st.slider("Seuil survente (Achat)", 15, 45, 30)
        rsi_high = st.slider("Seuil surachat (Vente)", 55, 85, 70)

try:
    raw_df = fetch_stock_data(ticker, period)

    if strategy_name == "SMA Crossover (Tendance)":
        df = sma_crossover_strategy(raw_df, short_win, long_win, fee_pct)
    else:
        df = rsi_strategy(raw_df, rsi_win, rsi_low, rsi_high, fee_pct)

    strat_metrics = compute_metrics(df["Strategy_Return"], df["Strategy_Equity"])
    market_metrics = compute_metrics(df["Market_Return"], df["Market_Equity"])
    nb_trades = int(df["Position"].diff().abs().sum())

    # Métriques clés
    col1, col2, col3, col4 = st.columns(4)
    col1.metric(
        "Rendement Stratégie",
        f"{strat_metrics['total_return_pct']} %",
        f"{round(strat_metrics['total_return_pct'] - market_metrics['total_return_pct'], 2)} % vs Marché",
    )
    col2.metric("Ratio de Sharpe", strat_metrics["sharpe_ratio"])
    col3.metric("Max Drawdown", f"{strat_metrics['max_drawdown_pct']} %")
    col4.metric("Ordres exécutés", nb_trades)

    # Graphique 1 : Évolution du capital
    fig_eq = go.Figure()
    fig_eq.add_trace(go.Scatter(x=df.index, y=df["Strategy_Equity"], name="Stratégie", line=dict(width=2.5, color="#00CC96")))
    fig_eq.add_trace(go.Scatter(x=df.index, y=df["Market_Equity"], name="Buy & Hold", line=dict(dash="dash", color="#AB63FA")))
    fig_eq.update_layout(title=f"Performance cumulée : {ticker}", yaxis_title="Capital normalisé", template="plotly_dark", height=380)
    st.plotly_chart(fig_eq, use_container_width=True)

    # Graphique 2 : Cours de l'action et signaux d'achat/vente
    buys = df[df["Position"].diff() == 1]
    sells = df[df["Position"].diff() == -1]

    fig_price = go.Figure()
    fig_price.add_trace(go.Scatter(x=df.index, y=df["Close"], name="Prix de clôture", line=dict(color="#636EFA", width=1.5)))

    if "SMA_Short" in df.columns:
        fig_price.add_trace(go.Scatter(x=df.index, y=df["SMA_Short"], name=f"SMA {short_win}", line=dict(width=1, color="#FFA15A")))
        fig_price.add_trace(go.Scatter(x=df.index, y=df["SMA_Long"], name=f"SMA {long_win}", line=dict(width=1, color="#EF553B")))

    fig_price.add_trace(go.Scatter(
        x=buys.index, y=buys["Close"], mode="markers", name="Achat",
        marker=dict(symbol="triangle-up", size=11, color="#00CC96")
    ))
    fig_price.add_trace(go.Scatter(
        x=sells.index, y=sells["Close"], mode="markers", name="Vente",
        marker=dict(symbol="triangle-down", size=11, color="#EF553B")
    ))
    fig_price.update_layout(title=f"Signaux d'exécution sur {ticker}", yaxis_title="Prix", template="plotly_dark", height=380)
    st.plotly_chart(fig_price, use_container_width=True)

except Exception as e:
    st.error(f"Erreur : {e}")