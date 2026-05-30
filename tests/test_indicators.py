import numpy as np
import pandas as pd

from stocks_scanner.indicators import rolling_max, rolling_min, rsi, sma


def test_sma_basic():
    s = pd.Series([1, 2, 3, 4, 5])
    out = sma(s, 3)
    assert np.isnan(out.iloc[0])
    assert np.isnan(out.iloc[1])
    assert out.iloc[2] == 2.0
    assert out.iloc[4] == 4.0


def test_rsi_constant_series_is_nan_or_neutral():
    s = pd.Series([10.0] * 30)
    r = rsi(s, 14).dropna()
    # No movement → avg_loss is 0 → rs is NA → rsi is NA
    assert r.isna().all() or (r == 100).all()


def test_rsi_uptrend_is_high():
    s = pd.Series(np.linspace(10, 50, 60))
    r = rsi(s, 14).dropna()
    assert r.iloc[-1] > 70


def test_rolling_max_min():
    s = pd.Series([1, 3, 2, 5, 4])
    assert rolling_max(s, 3).iloc[-1] == 5
    assert rolling_min(s, 3).iloc[-1] == 2
