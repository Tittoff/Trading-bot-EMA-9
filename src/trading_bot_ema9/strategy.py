from .models import Signal


def exponential_moving_average(values: list[float], period: int) -> float:
    if period < 2:
        raise ValueError("La période doit être supérieure ou égale à 2")
    if len(values) < period:
        raise ValueError("Pas assez de valeurs pour calculer l'EMA")
    alpha = 2 / (period + 1)
    ema = sum(values[:period]) / period
    for value in values[period:]:
        ema = alpha * value + (1 - alpha) * ema
    return ema


class Ema9Strategy:
    def __init__(self, period: int = 9, trend_ema_period: int | None = None) -> None:
        if period < 2:
            raise ValueError("La période doit être supérieure ou égale à 2")
        if trend_ema_period is not None and trend_ema_period < 2:
            raise ValueError("La période de tendance doit être supérieure ou égale à 2")
        self.period = period
        self.trend_ema_period = trend_ema_period
        self._closes: list[float] = []
        self._last_timestamp: int | None = None

    @property
    def last_timestamp(self) -> int | None:
        return self._last_timestamp

    def prime(self, candles: list[list[float]]) -> None:
        ordered = sorted(candles, key=lambda candle: candle[0])
        self._closes = [float(candle[4]) for candle in ordered]
        self._last_timestamp = int(ordered[-1][0]) if ordered else None

    def update(self, candle: list[float]) -> Signal | None:
        timestamp = int(candle[0])
        close = float(candle[4])
        if self._last_timestamp is not None and timestamp <= self._last_timestamp:
            return None
        previous_close = self._closes[-1] if self._closes else None
        previous_ema = None
        if len(self._closes) >= self.period:
            previous_ema = exponential_moving_average(self._closes, self.period)
        self._closes.append(close)
        self._last_timestamp = timestamp
        if previous_close is None or previous_ema is None or len(self._closes) < self.period + 1:
            return None
        current_ema = exponential_moving_average(self._closes, self.period)
        current_trend_ema = None
        if self.trend_ema_period is not None:
            if len(self._closes) < self.trend_ema_period:
                return None
            current_trend_ema = exponential_moving_average(self._closes, self.trend_ema_period)
        if previous_close <= previous_ema and close > current_ema:
            if current_trend_ema is not None and close <= current_trend_ema:
                return None
            return Signal("long", timestamp, close, current_ema, current_trend_ema)
        if previous_close >= previous_ema and close < current_ema:
            if current_trend_ema is not None and close >= current_trend_ema:
                return None
            return Signal("short", timestamp, close, current_ema, current_trend_ema)
        return None
