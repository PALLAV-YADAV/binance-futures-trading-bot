from decimal import Decimal

from .exceptions import ValidationError
from .validators import (
    decimal_to_str,
    is_multiple_of,
    normalize_order_type,
    normalize_side,
    normalize_symbol,
    to_decimal,
)


class TradingBot:
    def __init__(self, client, logger):
        self.client = client
        self.logger = logger
        self._exchange_info_cache = None

    def _exchange_info(self):
        if self._exchange_info_cache is None:
            self._exchange_info_cache = self.client.get_exchange_info()
        return self._exchange_info_cache

    def _symbol_info(self, symbol: str) -> dict:
        exchange_info = self._exchange_info()
        for item in exchange_info.get("symbols", []):
            if item.get("symbol") == symbol:
                return item
        raise ValidationError(f"Symbol not found in exchangeInfo: {symbol}")

    def _filters(self, symbol: str) -> dict:
        symbol_info = self._symbol_info(symbol)
        if symbol_info.get("status") != "TRADING":
            raise ValidationError(f"{symbol} is not in TRADING status")

        filters = {f["filterType"]: f for f in symbol_info.get("filters", [])}

        if "PRICE_FILTER" not in filters:
            raise ValidationError(f"PRICE_FILTER missing for {symbol}")
        if "LOT_SIZE" not in filters:
            raise ValidationError(f"LOT_SIZE missing for {symbol}")

        return filters

    def _validate_exchange_rules(self, symbol: str, order_type: str, quantity: Decimal, price: Decimal | None):
        filters = self._filters(symbol)

        lot_filter = filters["LOT_SIZE"]
        market_lot_filter = filters.get("MARKET_LOT_SIZE", lot_filter)
        price_filter = filters["PRICE_FILTER"]

        if order_type == "MARKET":
            step = Decimal(market_lot_filter["stepSize"])
            min_qty = Decimal(market_lot_filter["minQty"])
            max_qty = Decimal(market_lot_filter["maxQty"])
        else:
            step = Decimal(lot_filter["stepSize"])
            min_qty = Decimal(lot_filter["minQty"])
            max_qty = Decimal(lot_filter["maxQty"])

        if quantity < min_qty or quantity > max_qty:
            raise ValidationError(
                f"quantity for {symbol} must be between {min_qty} and {max_qty} for {order_type}"
            )

        if not is_multiple_of(quantity, step):
            raise ValidationError(
                f"quantity must match stepSize {step} for {symbol}"
            )

        if order_type == "LIMIT":
            if price is None:
                raise ValidationError("price is required for LIMIT orders")

            tick_size = Decimal(price_filter["tickSize"])
            min_price = Decimal(price_filter["minPrice"])
            max_price = Decimal(price_filter["maxPrice"])

            if price < min_price or price > max_price:
                raise ValidationError(
                    f"price for {symbol} must be between {min_price} and {max_price}"
                )

            if not is_multiple_of(price, tick_size):
                raise ValidationError(
                    f"price must match tickSize {tick_size} for {symbol}"
                )

    def place_order(self, symbol: str, side: str, order_type: str, quantity, price=None, dry_run: bool = False):
        symbol = normalize_symbol(symbol)
        side = normalize_side(side)
        order_type = normalize_order_type(order_type)

        quantity_dec = to_decimal(quantity, "quantity")
        price_dec = to_decimal(price, "price") if price is not None else None

        self._validate_exchange_rules(symbol, order_type, quantity_dec, price_dec)

        request_payload = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": decimal_to_str(quantity_dec),
        }

        if order_type == "LIMIT":
            request_payload["timeInForce"] = "GTC"
            request_payload["price"] = decimal_to_str(price_dec)

        summary = {
            "symbol": symbol,
            "side": side,
            "type": order_type,
            "quantity": decimal_to_str(quantity_dec),
            "price": decimal_to_str(price_dec) if price_dec is not None else None,
            "dry_run": dry_run,
        }

        if dry_run:
            return {
                "request": request_payload,
                "summary": summary,
                "response": {
                    "dry_run": True,
                    "message": "No API call made",
                },
            }

        response = self.client.create_order(request_payload)

        return {
            "request": request_payload,
            "summary": summary,
            "response": response,
        }