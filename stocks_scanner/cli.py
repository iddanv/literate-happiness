from pathlib import Path

import click
import pandas as pd
from rich.console import Console
from rich.table import Table

from .config import load_settings
from .data import fetch_daily_bars, make_client, read_tickers
from .scanners import ALL_SCANS, run_all

console = Console()


@click.command()
@click.option(
    "--tickers",
    "tickers_path",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    default=None,
    help="CSV file with a 'ticker' column. Defaults to tickers.csv at the repo root.",
)
@click.option(
    "--scan",
    "scans",
    type=click.Choice(list(ALL_SCANS.keys()) + ["all"]),
    multiple=True,
    default=("all",),
    help="Which scans to run. Repeatable.",
)
@click.option(
    "--out",
    "out_path",
    type=click.Path(dir_okay=False, path_type=Path),
    default=None,
    help="Optional CSV path to write the signals to.",
)
def main(tickers_path: Path | None, scans: tuple[str, ...], out_path: Path | None) -> None:
    cfg = load_settings()
    path = tickers_path or cfg.default_tickers_csv
    tickers = read_tickers(path)
    client = make_client(cfg)

    selected = set(ALL_SCANS) if "all" in scans else set(scans)

    rows: list[dict] = []
    with console.status(f"[bold]Scanning {len(tickers)} tickers..."):
        for t in tickers:
            try:
                df = fetch_daily_bars(client, t, cfg.lookback_days)
            except Exception as e:  # network / API errors per ticker shouldn't kill the run
                console.print(f"[yellow]{t}: fetch failed ({e})[/yellow]")
                continue
            if df.empty:
                console.print(f"[yellow]{t}: no data[/yellow]")
                continue
            signals = [s for s in run_all(t, df, cfg) if s.rule in selected]
            for s in signals:
                rows.append(
                    {
                        "ticker": s.ticker,
                        "rule": s.rule,
                        "detail": s.detail,
                        "close": s.close,
                        "date": s.date.strftime("%Y-%m-%d"),
                    }
                )

    if not rows:
        console.print("[bold green]No signals.[/bold green]")
        return

    df_out = pd.DataFrame(rows).sort_values(["rule", "ticker"]).reset_index(drop=True)

    table = Table(title=f"Signals ({len(df_out)})")
    for col in df_out.columns:
        table.add_column(col)
    for _, r in df_out.iterrows():
        table.add_row(*(str(v) for v in r.tolist()))
    console.print(table)

    if out_path:
        df_out.to_csv(out_path, index=False)
        console.print(f"[bold]Wrote[/bold] {out_path}")


if __name__ == "__main__":
    main()
