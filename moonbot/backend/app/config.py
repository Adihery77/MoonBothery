import os
from dotenv import load_dotenv

load_dotenv()

BINANCE_ENV = os.getenv("BINANCE_ENV", "demo").lower()
BASE_URL = "https://fapi.binance.com" if BINANCE_ENV == "live" else "https://demo-fapi.binance.com"
API_KEY = os.getenv("BINANCE_API_KEY", "")
API_SECRET = os.getenv("BINANCE_API_SECRET", "")
STARTING_BALANCE = float(os.getenv("STARTING_BALANCE_USDT", "1"))
STRATEGY = os.getenv("STRATEGY", "scalping_conservative")
EXECUTION_ENABLED = os.getenv("EXECUTION_ENABLED", "false").lower() == "true"
APP_API_TOKEN = os.getenv("APP_API_TOKEN", "")

# Fixed margin: position margin never compounds as wallet balance grows.
FIXED_MARGIN_USDT = float(os.getenv("FIXED_MARGIN_USDT", "1"))
LEVERAGE = int(os.getenv("LEVERAGE", "5"))
MAX_OPEN_POSITIONS = int(os.getenv("MAX_OPEN_POSITIONS", "1"))
DAILY_LOSS_LIMIT_USDT = float(os.getenv("DAILY_LOSS_LIMIT_USDT", "0.25"))
