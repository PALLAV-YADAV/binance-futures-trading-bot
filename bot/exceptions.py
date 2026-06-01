class TradingBotError(Exception):
    """Base exception for the trading bot."""


class ValidationError(TradingBotError):
    """Raised when user input or exchange-rule validation fails."""


class APIError(TradingBotError):
    """Raised when Binance returns an API error response."""


class NetworkError(TradingBotError):
    """Raised when the HTTP request fails."""