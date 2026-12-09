from abc import ABC, abstractmethod
from dataclasses import dataclass

from megamind.domain.candle import Candles


@dataclass(frozen=True)
class IchimokuResult:
    is_close_above_cloud: bool
    is_close_under_cloud: bool


class IchimokuCalculator(ABC):
    @property
    @abstractmethod
    def min_candles(self) -> int: ...

    @abstractmethod
    def compute(self, candles: Candles) -> IchimokuResult: ...
