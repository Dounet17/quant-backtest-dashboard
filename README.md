# Quantitative Backtesting Dashboard

Application web interactive permettant de tester, visualiser et comparer des stratégies de trading algorithmique sur des données boursières historiques face à une approche *Buy & Hold*.

![Aperçu du tableau de bord](assets/dashboard.png)

## Fonctionnalités
* **Données de marché en temps réel :** Récupération et nettoyage automatique des séries temporelles OHLCV via l'API Yahoo Finance (`yfinance`).
* **Simulation sans biais d'anticipation :** Calcul de signaux par croisement de moyennes mobiles (*SMA Crossover*) avec décalage d'exécution (`shift(1)`) pour éviter le *look-ahead bias*.
* **Évaluation du risque et de la performance :** Calcul automatique du rendement cumulé, du ratio de Sharpe annualisé et du *Max Drawdown*.
* **Visualisation interactive :** Graphiques dynamiques réalisés avec `Plotly` et interface utilisateur réactive sous `Streamlit`.

## Architecture du projet
```text
quant-backtest-dashboard/
├── assets/
│   └── dashboard.png    # Capture d'écran de l'interface
├── src/
│   ├── data.py          # Téléchargement et prétraitement des données
│   ├── strategies.py    # Logique des signaux et calcul des rendements
│   └── metrics.py       # Métriques financières (Sharpe, Drawdown)
├── app.py               # Point d'entrée de l'application Streamlit
├── requirements.txt     # Dépendances Python
└── README.md