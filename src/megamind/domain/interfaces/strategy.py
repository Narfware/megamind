from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import StrEnum

from megamind.domain.candle import Candles


class Operation(StrEnum):
    BUY = "buy"
    SELL = "sell"
    HOLD = "hold"


@dataclass(frozen=True)
class StrategyResult:
    operation: Operation


class Strategy(ABC):
    @property
    @abstractmethod
    def min_candles(self) -> int:
        """Velas necesarias para poder decidir. Con menos, `compute` falla."""

    @abstractmethod
    def compute(self, candles: Candles) -> StrategyResult:
        """Decide con las velas dadas, la última es la actual. Sin efectos."""
