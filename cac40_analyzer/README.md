# CAC40 Analyzer (Educational)

**⚠️ Avertissement :**
Ce projet est un **outil éducatif / de recherche** pour analyser des données intraday du CAC 40 et **simuler** des règles de trading.
- Il **n’exécute aucun ordre**
- Il ne se connecte à **aucun courtier**
- Il ne constitue **pas** un conseil financier

## Fonctionnalités
- Chargement de données OHLCV via CSV (timestamp, open, high, low, close, volume)
- Indicateurs (SMA/EMA/RSI/ATR/Z-score)
- Stratégies simples : breakout, mean reversion, momentum
- Backtest (1 position à la fois) avec frais + slippage
- Rapport JSON + dashboard Streamlit

## Installation
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Lancer un backtest (CLI)
```bash
python -m cac40_app backtest --csv data/sample_px1_1min.csv --strategy breakout --out outputs/report.json
```

## Lancer le dashboard (Streamlit)
```bash
streamlit run streamlit_app.py
```

## Format CSV attendu
Colonnes : `timestamp, open, high, low, close, volume`

- `timestamp` en ISO, interprété en UTC puis converti en Europe/Paris.

## Notes data / licence
Les données de marché temps réel peuvent être soumises à licence (ex: Euronext, LSEG, etc.).
Utilise uniquement des sources de données pour lesquelles tu as les droits.
