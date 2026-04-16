import pandas as pd
import numpy as np

from cac40_app.features.indicators import sma, ema, rsi, atr, zscore


def test_sma():
    s = pd.Series([1,2,3,4,5])
    out = sma(s, 3)
    assert np.isnan(out.iloc[0])
    assert out.iloc[2] == 2


def test_rsi_bounds():
    s = pd.Series(np.arange(1, 50))
    out = rsi(s, 14)
    assert ((out.dropna() >= 0) & (out.dropna() <= 100)).all()
