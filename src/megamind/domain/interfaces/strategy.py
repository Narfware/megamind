from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import StrEnum

from megamind.domain.candle import Candles


class Operation(StrEnum):
    BUY = "buy"
    SELL = "sell"
    HOLD = "hodl"


@dataclass(frozen=True)
class StrategyResult:
    operation: str


class Strategy(ABC):
    @abstractmethod
    def compute(self, candles: Candles) -> StrategyResult: ...
