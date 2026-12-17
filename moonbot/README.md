# MoonBot Scalper — Android + Binance USDⓈ-M Futures

Starter project (MVP) with a Kotlin Android client and a Python FastAPI backend.

## Safety / current scope
- The Android app never receives Binance API secrets. Credentials are configured on the backend host only.
- Backend defaults to Binance Futures Demo (`https://demo-fapi.binance.com`).
- The Adaptive signal engine calculates indicators and emits LONG/SHORT/WAIT signals.
- **Order execution is deliberately disabled in this starter** (`EXECUTION_ENABLED=false`). Do not enable live trading until bracket orders (exchange-side stop-loss/take-profit), position reconciliation, exchange filters/precision, rate-limit handling, and independent testing have been implemented and reviewed.
- `mode=both` means the app can display Demo and Live configuration/status; it does not mean simultaneous real-money trading. Live endpoint selection is guarded and remains disabled by default.
- No win rate or profit is guaranteed. Start with Demo only.

## Backend setup
Requires Python 3.11+.

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# edit .env; never commit it
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Health: `GET http://localhost:8000/health`
API docs: `http://localhost:8000/docs`

Set `BINANCE_API_KEY` and `BINANCE_API_SECRET` only in the backend environment if you want to test authenticated account connectivity. Create a Binance Futures Demo API key for Demo mode. Use a key with Futures trading permission only if needed; disable withdrawals and use IP restrictions. Do not put keys in the Android app, source control, screenshots, or chat.

For a phone on the same Wi-Fi, set the Android `BASE_URL` in `Api.kt` to your computer's LAN address, e.g. `http://192.168.1.10:8000/`. For real deployment use HTTPS behind a reverse proxy, authentication, rate limits, and firewall rules. Do not expose port 8000 publicly.

## Android build
Requires Android Studio with Android SDK and JDK 17.

1. Open the `android/` directory in Android Studio.
2. Allow Gradle sync to download dependencies.
3. Set `BASE_URL` in `Api.kt` to the backend HTTPS/LAN URL reachable by the device.
4. Select **Build → Build Bundle(s) / APK(s) → Build APK(s)**.
5. Debug APK output: `android/app/build/outputs/apk/debug/app-debug.apk`.

Command line (from `android/`):

```bash
gradle assembleDebug
```

For a distributable release, configure a private signing key in Android Studio (never commit keystore/passwords), then use **Build → Generate Signed Bundle / APK**.

## Adaptive strategy defaults
- Starting paper balance: 100 USDT
- Strategy: EMA 9/21/50 trend alignment + RSI(14) + MACD histogram + volume confirmation
- A signal requires multiple confirmations; otherwise WAIT
- This is a demonstration signal model, not a validated trading edge. Backtest with fees, funding, slippage, and out-of-sample data before considering any deployment.

## API
- `GET /health`
- `GET /api/config`
- `GET /api/market/{symbol}`
- `GET /api/signal/{symbol}`
- `POST /api/bot/start` — starts signal monitoring only
- `POST /api/bot/stop`
- `GET /api/bot/status`
- `POST /api/binance/account-check` — signed account read test; requires backend credentials

## Production hardening before any live orders
Implement and test exchange-side STOP_MARKET and TAKE_PROFIT_MARKET protection before entry, exact quantity/price rounding from exchangeInfo filters, one-way/hedge-mode handling, max notional and daily-loss caps, duplicate-order idempotency, reconnect/reconciliation, persistent audit logs, user authentication, secret encryption/rotation, and alerting. Keep execution disabled until all are complete.

## MoonBothery update 0.2.0
- Android application label and application ID updated for MoonBothery.
- Backend exposes `/api/prices` for all active USDT-margined perpetual symbols and `/api/market/{symbol}` uses closed 3-minute candles.
- Fixed-margin configuration is explicit (`FIXED_MARGIN_USDT`); balance growth does not increase the margin.
- Android control endpoints require a private `APP_API_TOKEN`; configure it only on the backend and never commit `.env`.
- GitHub Actions workflow builds a debug APK artifact when manually dispatched or Android files change.

**Important:** this is still a signal-monitoring build. Auto execution remains disabled. API credentials remain backend-only. Do not use live keys or real funds until exchange-side stop-loss/take-profit, sizing filters, reconciliation, and testnet validation are implemented.

## Stage 2 Android dashboard
- Replaced starter screen with a dashboard showing backend status, configuration, selectable USDT perpetual pairs and a 5-second price refresh.
- Backend address is configurable; default is localhost for a backend running on the same Android device.
- This screen does not collect Binance API secrets. Credentials must be handled by a dedicated secure backend flow and never hardcoded into the APK.
- Start/Stop buttons currently control signal monitoring only; they do not place orders.
