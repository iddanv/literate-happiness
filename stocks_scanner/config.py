import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv

ROOT = Path(__file__).resolve().parent.parent
load_dotenv(ROOT / ".env")


@dataclass(frozen=True)
class Settings:
    polygon_api_key: str
    default_tickers_csv: Path = ROOT / "tickers.csv"
    lookback_days: int = 260
    sma_short: int = 50
    sma_long: int = 200
    rsi_period: int = 14
    rsi_overbought: float = 70.0
    rsi_oversold: float = 30.0
    volume_spike_mult: float = 2.0
    volume_avg_window: int = 20
    breakout_window: int = 20


def load_settings() -> Settings:
    key = os.environ.get("POLYGON_API_KEY", "").strip()
    if not key or key == "your_polygon_api_key_here":
        raise RuntimeError(
            "POLYGON_API_KEY is not set. Copy .env.example to .env and add your key."
        )
    return Settings(polygon_api_key=key)
