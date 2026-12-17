from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from .config import BINANCE_ENV, STARTING_BALANCE, STRATEGY, EXECUTION_ENABLED, APP_API_TOKEN, FIXED_MARGIN_USDT, LEVERAGE, MAX_OPEN_POSITIONS, DAILY_LOSS_LIMIT_USDT
from .binance import klines, account_check, exchange_info, ticker_prices
from .strategy import adaptive_signal

app = FastAPI(title="MoonBothery API", version="0.2.0")
# Native Android networking; browser CORS is not used.
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["GET", "POST", "OPTIONS"], allow_headers=["*"], allow_credentials=False)
state = {"running": False, "symbol": "BTCUSDT", "mode": "demo", "last_signal": None, "auto_trade": False}

def auth(token: str | None):
    if not APP_API_TOKEN or APP_API_TOKEN == "change-me":
        raise HTTPException(503, "Set a private APP_API_TOKEN on the backend before using control endpoints")
    if token != APP_API_TOKEN:
        raise HTTPException(401, "Invalid app token")

@app.get("/health")
async def health():
    return {"ok": True, "service": "moonbothery-api"}

@app.get("/api/config")
async def get_config():
    return {"app": "MoonBothery", "mode": "demo", "active_exchange_environment": BINANCE_ENV,
            "starting_balance_usdt": STARTING_BALANCE, "strategy": STRATEGY,
            "execution_enabled": EXECUTION_ENABLED, "execution_status": "DISABLED_UNTIL_PROTECTION_TESTS",
            "margin_mode": "FIXED", "fixed_margin_usdt": FIXED_MARGIN_USDT, "leverage": LEVERAGE,
            "max_open_positions": MAX_OPEN_POSITIONS, "daily_loss_limit_usdt": DAILY_LOSS_LIMIT_USDT}

@app.get("/api/market/{symbol}")
async def market(symbol: str):
    try:
        data = await klines(symbol, "3m")
        return {"symbol": symbol.upper(), "last_price": float(data[-2][4]), "interval": "3m", "closed_candles": len(data)-1}
    except Exception as e: raise HTTPException(502, str(e))

@app.get("/api/prices")
async def prices():
    try:
        data = await ticker_prices()
        info = await exchange_info()
        tradable = {x["symbol"] for x in info.get("symbols", []) if x.get("contractType") == "PERPETUAL" and x.get("quoteAsset") == "USDT" and x.get("status") == "TRADING"}
        return [{"symbol": x["symbol"], "price": x["price"]} for x in data if x["symbol"] in tradable]
    except Exception as e: raise HTTPException(502, str(e))

@app.get("/api/signal/{symbol}")
async def signal(symbol: str):
    try:
        candles = await klines(symbol, "3m")
        result = adaptive_signal(candles)
        state["last_signal"] = {"symbol": symbol.upper(), **result}
        return state["last_signal"]
    except Exception as e: raise HTTPException(502, str(e))

@app.post("/api/bot/start")
async def start(symbol: str = "BTCUSDT", x_api_token: str | None = Header(default=None)):
    auth(x_api_token)
    state.update({"running": True, "symbol": symbol.upper()})
    return {"running": True, "symbol": state["symbol"], "message": "Signal monitoring only. No orders are submitted."}

@app.post("/api/bot/stop")
async def stop(x_api_token: str | None = Header(default=None)):
    auth(x_api_token)
    state["running"] = False
    state["auto_trade"] = False
    return {"running": False, "auto_trade": False}

@app.get("/api/bot/status")
async def status(): return state

@app.post("/api/binance/account-check")
async def account(x_api_token: str | None = Header(default=None)):
    auth(x_api_token)
    try: return await account_check()
    except Exception as e: raise HTTPException(502, str(e))
