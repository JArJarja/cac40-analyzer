import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt

from cac40_app.data.providers import CSVProvider
from cac40_app.strategies.breakout import BreakoutStrategy
from cac40_app.strategies.mean_reversion import MeanReversionStrategy
from cac40_app.strategies.momentum import MomentumStrategy
from cac40_app.backtest.engine import run_backtest
from cac40_app.reporting.report import make_report

st.set_page_config(page_title="CAC40 Analyzer (Educational)", layout="wide")

st.title("CAC40 Analyzer — outil éducatif (aucun trading réel)")
st.warning("Cet outil est fourni à des fins éducatives / recherche. Il ne passe AUCUN ordre et ne constitue pas un conseil financier.")

with st.sidebar:
    st.header("Données")
    csv_path = st.text_input("Chemin CSV (timestamp,open,high,low,close,volume)", "data/sample_px1_1min.csv")
    tz = st.text_input("Timezone", "Europe/Paris")

    st.header("Stratégie")
    strat_name = st.selectbox("Choix", ["breakout", "mean_reversion", "momentum"])

    st.header("Backtest")
    fee_bps = st.number_input("Frais (bps)", min_value=0.0, value=1.0, step=0.5)
    slippage_bps = st.number_input("Slippage (bps)", min_value=0.0, value=1.0, step=0.5)
    max_hold = st.number_input("Max holding (bars)", min_value=1, value=60, step=5)

    run = st.button("Run")

if run:
    provider = CSVProvider(csv_path, timezone=tz)
    md = provider.load(symbol="CAC40")
    df = md.df

    if strat_name == "breakout":
        strat = BreakoutStrategy()
    elif strat_name == "mean_reversion":
        strat = MeanReversionStrategy()
    else:
        strat = MomentumStrategy()

    sigs = strat.generate_signals(df)
    res = run_backtest(df, sigs, fee_bps=float(fee_bps), slippage_bps=float(slippage_bps), max_hold_bars=int(max_hold))
    report = make_report(res.equity_curve, res.trades, extra={'strategy': strat.name})

    c1, c2 = st.columns([2, 1])
    with c1:
        st.subheader("Prix & signaux")
        fig, ax = plt.subplots(figsize=(12, 4))
        df['close'].plot(ax=ax, lw=1)
        ax.set_ylabel("Close")
        ax.set_xlabel("Time")
        st.pyplot(fig)

        st.subheader("Equity curve")
        fig2, ax2 = plt.subplots(figsize=(12, 3))
        res.equity_curve.plot(ax=ax2, lw=1)
        ax2.set_ylabel("Equity")
        st.pyplot(fig2)

    with c2:
        st.subheader("Résumé")
        st.json(report)
        st.subheader("Trades (top 50)")
        st.dataframe(res.trades.head(50))

st.caption("Données non fournies. Utilise un flux/licence valide ou des CSV. Aucun ordre n'est exécuté.")
