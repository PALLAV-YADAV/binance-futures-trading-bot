from typing import Optional

import typer
from rich.console import Console
from rich.table import Table

from bot.client import BinanceFuturesClient
from bot.config import settings
from bot.exceptions import TradingBotError
from bot.logging_config import setup_logger
from bot.service import TradingBot

app = typer.Typer(add_completion=False, help="Binance Futures Testnet trading bot")
console = Console()


def _make_summary_table(title: str, data: dict) -> Table:
    table = Table(title=title, show_header=True, header_style="bold")
    table.add_column("Field", style="cyan", no_wrap=True)
    table.add_column("Value", style="white")
    for key, value in data.items():
        table.add_row(str(key), str(value))
    return table


def _print_response(response: dict):

    resp = response.get("response", {})

    table = Table(
        title="Order Response",
        show_header=True,
        header_style="bold green",
    )

    table.add_column(
        "Field",
        style="cyan",
        no_wrap=True,
    )

    table.add_column(
        "Value",
        style="white",
    )

    fields = [
        "orderId",
        "status",
        "executedQty",
        "avgPrice",
        "origQty",
        "price",
        "symbol",
        "side",
        "type",
    ]

    for field in fields:

        value = resp.get(field)

        if value is None:

            if field == "avgPrice":
                value = "N/A"

            else:
                continue

        table.add_row(
            field,
            str(value),
        )

    console.print(table)
@app.command()
def place_order(
    symbol: str = typer.Argument(..., help="Example: BTCUSDT"),
    side: str = typer.Argument(..., help="BUY or SELL"),
    order_type: str = typer.Argument(..., help="MARKET or LIMIT"),
    quantity: str = typer.Argument(..., help="Order quantity"),
    price: Optional[str] = typer.Option(None, "--price", help="Required for LIMIT orders"),
    dry_run: bool = typer.Option(False, "--dry-run", help="Validate only, do not hit the API"),
    log_level: str = typer.Option("INFO", "--log-level", help="INFO, DEBUG, ERROR, ..."),
    api_key: Optional[str] = typer.Option(None, "--api-key", help="Override env API key"),
    api_secret: Optional[str] = typer.Option(None, "--api-secret", help="Override env API secret"),
    base_url: Optional[str] = typer.Option(None, "--base-url", help="Override env base URL"),
):
    logger = setup_logger(settings.log_file, log_level)

    effective_base_url = base_url or settings.base_url
    effective_api_key = api_key or settings.api_key
    effective_api_secret = api_secret or settings.api_secret

    request_preview = {
        "symbol": symbol,
        "side": side,
        "type": order_type,
        "quantity": quantity,
        "price": price,
        "base_url": effective_base_url,
        "dry_run": dry_run,
    }

    console.print(_make_summary_table("Order Request", request_preview))

    try:
        client = BinanceFuturesClient(
            base_url=effective_base_url,
            api_key=effective_api_key,
            api_secret=effective_api_secret,
            recv_window=settings.recv_window,
            timeout=settings.timeout,
            logger=logger,
        )

        bot = TradingBot(client=client, logger=logger)
        result = bot.place_order(
            symbol=symbol,
            side=side,
            order_type=order_type,
            quantity=quantity,
            price=price,
            dry_run=dry_run,
        )

        console.print(_make_summary_table("Validated Payload", result["request"]))
        _print_response(result)

        if dry_run:
            console.print("[yellow]DRY RUN[/yellow] No order was sent.")
        else:
            console.print("[bold green]SUCCESS[/bold green] Order request completed.")

    except TradingBotError as exc:
        logger.exception("Trading bot error: %s", exc)
        console.print(f"[bold red]FAILED[/bold red] {exc}")
        raise typer.Exit(code=1)
    except Exception as exc:
        logger.exception("Unexpected error: %s", exc)
        console.print(f"[bold red]FAILED[/bold red] {exc}")
        raise typer.Exit(code=1)


if __name__ == "__main__":
    app()