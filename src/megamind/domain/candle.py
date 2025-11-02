from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Candle:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float


class Candles(list[Candle]):
    def closes(self):
        return [candle.close for candle in self]

    def highs(self):
        return [candle.high for candle in self]

    def lows(self):
        return [candle.low for candle in self]
