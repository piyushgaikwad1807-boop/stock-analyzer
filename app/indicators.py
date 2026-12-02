import numpy as np
import pandas as pd


def ema(series: pd.Series, period: int) -> pd.Series:
    return series.ewm(span=period, adjust=False).mean()


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    delta = close.diff()
    gains = delta.clip(lower=0)
    losses = -delta.clip(upper=0)
    avg_gain = gains.ewm(alpha=1 / period, adjust=False, min_periods=period).mean()
    avg_loss = losses.ewm(alpha=1 / period, adjust=False, min_periods=period).mean()
    rs = avg_gain / avg_loss.replace(0, np.nan)
    return 100 - (100 / (1 + rs))


def true_range(high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
    previous_close = close.shift(1)
    ranges = pd.concat(
        [high - low, (high - previous_close).abs(), (low - previous_close).abs()],
        axis=1,
    )
    return ranges.max(axis=1)


def atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
    return true_range(high, low, close).ewm(
        alpha=1 / period, adjust=False, min_periods=period
    ).mean()


def vwap(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series) -> pd.Series:
    typical = (high + low + close) / 3
    cumulative_volume = volume.cumsum().replace(0, np.nan)
    return (typical * volume).cumsum() / cumulative_volume


def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    out["ema_fast"] = ema(out["Close"], 9)
    out["ema_slow"] = ema(out["Close"], 20)
    out["rsi"] = rsi(out["Close"], 14)
    out["atr"] = atr(out["High"], out["Low"], out["Close"], 14)
    out["vwap"] = vwap(out["High"], out["Low"], out["Close"], out["Volume"])

    ema12 = ema(out["Close"], 12)
    ema26 = ema(out["Close"], 26)
    out["macd"] = ema12 - ema26
    out["macd_signal"] = ema(out["macd"], 9)
    out["macd_histogram"] = out["macd"] - out["macd_signal"]

    out["session_high"] = out["High"].expanding().max()
    out["session_low"] = out["Low"].expanding().min()
    return out


def opening_range(df: pd.DataFrame, minutes: int = 15) -> tuple[float | None, float | None]:
    if df.empty:
        return None, None

    start = df.index[0]
    end = start + pd.Timedelta(minutes=minutes)
    opening = df[df.index <= end]
    if opening.empty:
        return None, None
    return float(opening["High"].max()), float(opening["Low"].min())


def setup_signal(df: pd.DataFrame) -> dict:
    if len(df) < 20:
        return {"side": "HOLD", "reason": "Waiting for enough intraday data", "confidence": 0}

    latest = df.iloc[-1]
    close = float(latest["Close"])
    atr_value = float(latest["atr"])
    rsi_value = float(latest["rsi"])

    if pd.isna(atr_value) or pd.isna(rsi_value):
        return {"side": "HOLD", "reason": "Indicators are warming up", "confidence": 0}

    bullish = latest["ema_fast"] > latest["ema_slow"] and close > latest["vwap"]
    bearish = latest["ema_fast"] < latest["ema_slow"] and close < latest["vwap"]

    if bullish and rsi_value < 70:
        return {
            "side": "LONG",
            "reason": "Fast EMA above slow EMA, price above VWAP, and RSI below overbought",
            "confidence": min(95, int(55 + (rsi_value - 50) / 2 + (close / latest["vwap"] - 1) * 100)),
            "stop": close - 1.5 * atr_value,
            "target": close + 2.25 * atr_value,
        }

    if bearish and rsi_value > 30:
        return {
            "side": "SHORT",
            "reason": "Fast EMA below slow EMA, price below VWAP, and RSI above oversold",
            "confidence": min(95, int(55 + (50 - rsi_value) / 2 + (1 - close / latest["vwap"]) * 100)),
            "stop": close + 1.5 * atr_value,
            "target": close - 2.25 * atr_value,
        }

    return {"side": "HOLD", "reason": "No aligned bullish or bearish setup", "confidence": 0}
