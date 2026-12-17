import hashlib, hmac, time
from urllib.parse import urlencode
import httpx
from .config import BASE_URL, API_KEY, API_SECRET

async def exchange_info():
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(f"{BASE_URL}/fapi/v1/exchangeInfo")
        r.raise_for_status()
        return r.json()

async def ticker_prices():
    async with httpx.AsyncClient(timeout=15) as client:
        r = await client.get(f"{BASE_URL}/fapi/v1/ticker/price")
        r.raise_for_status()
        return r.json()

async def klines(symbol: str, interval: str = "3m", limit: int = 100):
    async with httpx.AsyncClient(timeout=12) as client:
        r = await client.get(f"{BASE_URL}/fapi/v1/klines", params={"symbol": symbol.upper(), "interval": interval, "limit": limit})
        r.raise_for_status()
        return r.json()

async def account_check():
    if not API_KEY or not API_SECRET:
        raise RuntimeError("Backend Binance API credentials are not configured")
    params = {"timestamp": int(time.time() * 1000), "recvWindow": 5000}
    query = urlencode(params)
    signature = hmac.new(API_SECRET.encode(), query.encode(), hashlib.sha256).hexdigest()
    async with httpx.AsyncClient(timeout=12) as client:
        r = await client.get(f"{BASE_URL}/fapi/v2/account?{query}&signature={signature}", headers={"X-MBX-APIKEY": API_KEY})
        r.raise_for_status()
        data = r.json()
        return {"canTrade": data.get("canTrade"), "totalWalletBalance": data.get("totalWalletBalance"), "availableBalance": data.get("availableBalance")}
