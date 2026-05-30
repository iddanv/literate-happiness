from dataclasses import dataclass

import pandas as pd

from .config import Settings
from .indicators import rolling_max, rolling_min, rsi, sma


@dataclass
class Signal:
    ticker: str
    rule: str
    detail: str
    close: float
    date: pd.Timestamp


def _last_two(s: pd.Series) -> tuple[float, float] | None:
    s = s.dropna()
    if len(s) < 2:
        return None
    return float(s.iloc[-2]), float(s.iloc[-1])


def scan_ma_crossover(ticker: str, df: pd.DataFrame, cfg: Settings) -> list[Signal]:
    short = sma(df["close"], cfg.sma_short)
    long_ = sma(df["close"], cfg.sma_long)
    diff = short - long_
    pair = _last_two(diff)
    if pair is None:
        return []
    prev, curr = pair
    last_close = float(df["close"].iloc[-1])
    last_date = df["date"].iloc[-1]
    if prev <= 0 < curr:
        return [Signal(ticker, "ma_crossover", "golden_cross_50_200", last_close, last_date)]
    if prev >= 0 > curr:
        return [Signal(ticker, "ma_crossover", "death_cross_50_200", last_close, last_date)]
    return []


def scan_rsi(ticker: str, df: pd.DataFrame, cfg: Settings) -> list[Signal]:
    r = rsi(df["close"], cfg.rsi_period).dropna()
    if r.empty:
        return []
    val = float(r.iloc[-1])
    last_close = float(df["close"].iloc[-1])
    last_date = df["date"].iloc[-1]
    if val >= cfg.rsi_overbought:
        return [Signal(ticker, "rsi", f"overbought_{val:.1f}", last_close, last_date)]
    if val <= cfg.rsi_oversold:
        return [Signal(ticker, "rsi", f"oversold_{val:.1f}", last_close, last_date)]
    return []


def scan_volume_spike(ticker: str, df: pd.DataFrame, cfg: Settings) -> list[Signal]:
    avg_vol = df["volume"].rolling(cfg.volume_avg_window, min_periods=cfg.volume_avg_window).mean()
    if avg_vol.dropna().empty:
        return []
    last_vol = float(df["volume"].iloc[-1])
    last_avg = float(avg_vol.iloc[-1])
    if last_avg <= 0:
        return []
    ratio = last_vol / last_avg
    if ratio >= cfg.volume_spike_mult:
        return [
            Signal(
                ticker,
                "volume_spike",
                f"{ratio:.1f}x_avg_{cfg.volume_avg_window}d",
                float(df["close"].iloc[-1]),
                df["date"].iloc[-1],
            )
        ]
    return []


def scan_breakout(ticker: str, df: pd.DataFrame, cfg: Settings) -> list[Signal]:
    # Use prior N closes (exclude today) so the latest close can break above/below it.
    prior_high = rolling_max(df["close"].shift(1), cfg.breakout_window)
    prior_low = rolling_min(df["close"].shift(1), cfg.breakout_window)
    if prior_high.dropna().empty:
        return []
    last_close = float(df["close"].iloc[-1])
    last_date = df["date"].iloc[-1]
    hi = float(prior_high.iloc[-1])
    lo = float(prior_low.iloc[-1])
    if last_close > hi:
        return [Signal(ticker, "breakout", f"above_{cfg.breakout_window}d_high_{hi:.2f}", last_close, last_date)]
    if last_close < lo:
        return [Signal(ticker, "breakout", f"below_{cfg.breakout_window}d_low_{lo:.2f}", last_close, last_date)]
    return []


ALL_SCANS = {
    "ma_crossover": scan_ma_crossover,
    "rsi": scan_rsi,
    "volume_spike": scan_volume_spike,
    "breakout": scan_breakout,
}


def run_all(ticker: str, df: pd.DataFrame, cfg: Settings) -> list[Signal]:
    out: list[Signal] = []
    for fn in ALL_SCANS.values():
        out.extend(fn(ticker, df, cfg))
    return out
