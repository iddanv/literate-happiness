# Stocks Scanner

Polygon.io-powered daily scanner for a small watchlist. Runs four built-in rules
against each ticker and prints any signals from the latest bar:

| Rule           | Triggers when                                               |
| -------------- | ----------------------------------------------------------- |
| `ma_crossover` | 50-day SMA crosses the 200-day SMA (golden / death cross)   |
| `rsi`          | 14-day RSI ≥ 70 (overbought) or ≤ 30 (oversold)             |
| `volume_spike` | Today's volume ≥ 2× the 20-day average volume               |
| `breakout`     | Today's close exceeds the prior 20-day high or low          |

All thresholds live in `stocks_scanner/config.py` — edit them in one place.

## Setup

### On the cloud (this repo)
```
pip install -r requirements.txt
cp .env.example .env       # then put your Polygon key in .env
python -m stocks_scanner
```

### On Windows (your local copy at `C:\Users\herso\OneDrive\Documents\Claude\Stocks_scanner`)

1. Clone or pull this branch into that folder:
   ```powershell
   cd "C:\Users\herso\OneDrive\Documents\Claude"
   git clone -b claude/upbeat-davinci-29bsN https://github.com/iddanv/literate-happiness.git Stocks_scanner
   cd Stocks_scanner
   ```
2. Create a virtualenv and install deps:
   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   pip install -r requirements.txt
   ```
3. Add your Polygon key:
   ```powershell
   copy .env.example .env
   notepad .env
   ```
4. Run a scan:
   ```powershell
   python -m stocks_scanner
   ```

## Usage

```
python -m stocks_scanner                                   # all scans, default tickers.csv
python -m stocks_scanner --scan rsi --scan breakout        # only these two
python -m stocks_scanner --tickers my_list.csv --out signals.csv
```

`tickers.csv` is just a one-column CSV with header `ticker`. Edit it freely.

## Layout

```
stocks_scanner/
  config.py      # thresholds + .env loading
  data.py        # Polygon client + tickers.csv reader
  indicators.py  # SMA, RSI, rolling high/low
  scanners.py    # the four scan rules + Signal dataclass
  cli.py         # `python -m stocks_scanner` entry point
tests/
  test_indicators.py
tickers.csv      # starter watchlist (30 large caps)
```

## Tests

```
pip install pytest
pytest
```
