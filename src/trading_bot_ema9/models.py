from dataclasses import dataclass


@dataclass(frozen=True)
class PositionState:
    side: str | None = None
    contracts: float = 0.0


@dataclass(frozen=True)
class Signal:
    side: str
    candle_timestamp: int
    close: float
    ema: float
    trend_ema: float | None = None
