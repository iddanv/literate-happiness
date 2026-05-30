from datetime import date, timedelta
from pathlib import Path

import pandas as pd
from polygon import RESTClient

from .config import Settings


def read_tickers(path: Path) -> list[str]:
    df = pd.read_csv(path)
    return [t.strip().upper() for t in df["ticker"].dropna().tolist() if t.strip()]


def fetch_daily_bars(
    client: RESTClient,
    ticker: str,
    lookback_days: int,
    end: date | None = None,
) -> pd.DataFrame:
    end = end or date.today()
    start = end - timedelta(days=lookback_days)
    aggs = client.list_aggs(
        ticker=ticker,
        multiplier=1,
        timespan="day",
        from_=start.isoformat(),
        to=end.isoformat(),
        adjusted=True,
        limit=50000,
    )
    rows = [
        {
            "date": pd.to_datetime(a.timestamp, unit="ms", utc=True).tz_convert(None).normalize(),
            "open": a.open,
            "high": a.high,
            "low": a.low,
            "close": a.close,
            "volume": a.volume,
        }
        for a in aggs
    ]
    if not rows:
        return pd.DataFrame(columns=["date", "open", "high", "low", "close", "volume"])
    df = pd.DataFrame(rows).sort_values("date").reset_index(drop=True)
    return df


def make_client(settings: Settings) -> RESTClient:
    return RESTClient(api_key=settings.polygon_api_key)
