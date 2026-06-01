from dataclasses import dataclass
import os

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    base_url: str = os.getenv("BINANCE_FUTURES_BASE_URL", "https://testnet.binancefuture.com").rstrip("/")
    api_key: str = os.getenv("BINANCE_API_KEY", "").strip()
    api_secret: str = os.getenv("BINANCE_API_SECRET", "").strip()
    recv_window: int = int(os.getenv("BINANCE_RECV_WINDOW", "5000"))
    timeout: int = int(os.getenv("BINANCE_TIMEOUT", "15"))
    log_file: str = os.getenv("BINANCE_LOG_FILE", "logs/trading_bot.log")


settings = Settings()