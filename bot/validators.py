import re
from decimal import Decimal, InvalidOperation

from .exceptions import ValidationError

_SYMBOL_RE = re.compile(r"^[A-Z0-9]{5,20}$")


def normalize_symbol(symbol: str) -> str:
    if not symbol or not isinstance(symbol, str):
        raise ValidationError("symbol is required")
    symbol = symbol.strip().upper()
    if not _SYMBOL_RE.match(symbol):
        raise ValidationError("symbol must look like BTCUSDT, ETHUSDT, etc.")
    return symbol


def normalize_side(side: str) -> str:
    if not side or not isinstance(side, str):
        raise ValidationError("side is required")
    side = side.strip().upper()
    if side not in {"BUY", "SELL"}:
        raise ValidationError("side must be BUY or SELL")
    return side


def normalize_order_type(order_type: str) -> str:
    if not order_type or not isinstance(order_type, str):
        raise ValidationError("order type is required")
    order_type = order_type.strip().upper()
    if order_type not in {"MARKET", "LIMIT"}:
        raise ValidationError("order type must be MARKET or LIMIT")
    return order_type


def to_decimal(value, field_name: str) -> Decimal:
    if value is None:
        raise ValidationError(f"{field_name} is required")
    try:
        d = Decimal(str(value))
    except (InvalidOperation, ValueError):
        raise ValidationError(f"{field_name} must be a valid decimal number")
    if d <= 0:
        raise ValidationError(f"{field_name} must be greater than 0")
    return d


def decimal_to_str(value: Decimal) -> str:
    text = format(value, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


def is_multiple_of(value: Decimal, step: Decimal) -> bool:
    if step <= 0:
        return False
    return value % step == 0