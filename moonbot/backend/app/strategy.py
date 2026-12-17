from statistics import mean

def ema(values: list[float], period: int) -> float:
    if len(values) < period: return 0.0
    alpha = 2 / (period + 1)
    out = mean(values[:period])
    for value in values[period:]: out = alpha * value + (1 - alpha) * out
    return out

def rsi(values: list[float], period: int = 14) -> float:
    if len(values) <= period: return 50.0
    changes = [values[i] - values[i - 1] for i in range(1, len(values))]
    gains = [max(x, 0) for x in changes[-period:]]
    losses = [max(-x, 0) for x in changes[-period:]]
    avg_gain, avg_loss = mean(gains), mean(losses)
    if avg_loss == 0: return 100.0 if avg_gain > 0 else 50.0
    rs = avg_gain / avg_loss
    return 100 - 100 / (1 + rs)

def adaptive_signal(candles: list[list]) -> dict:
    # Binance returns the currently forming candle last; do not trade on it.
    closed = candles[:-1] if len(candles) > 1 else candles
    closes = [float(c[4]) for c in closed]
    volumes = [float(c[5]) for c in closed]
    if len(closes) < 60:
        return {"signal": "WAIT", "score": 0, "reason": "Insufficient closed candles"}
    e9, e21, e50 = ema(closes, 9), ema(closes, 21), ema(closes, 50)
    r = rsi(closes)
    macd_now = ema(closes, 12) - ema(closes, 26)
    macd_prev = ema(closes[:-1], 12) - ema(closes[:-1], 26)
    vol_ratio = volumes[-1] / max(mean(volumes[-21:-1]), 1e-12)
    long_points = int(e9 > e21) + int(e21 > e50) + int(macd_now > macd_prev) + int(50 < r < 70) + int(vol_ratio >= 1.2)
    short_points = int(e9 < e21) + int(e21 < e50) + int(macd_now < macd_prev) + int(30 < r < 50) + int(vol_ratio >= 1.2)
    score = max(long_points, short_points) * 20
    signal = "LONG" if long_points >= 4 and long_points > short_points else "SHORT" if short_points >= 4 and short_points > long_points else "WAIT"
    return {"signal": signal, "score": score, "rsi14": round(r, 2), "ema9": round(e9, 8), "ema21": round(e21, 8), "ema50": round(e50, 8), "volume_ratio": round(vol_ratio, 2), "reason": "Closed-candle EMA trend + MACD momentum + RSI + volume confirmation"}
