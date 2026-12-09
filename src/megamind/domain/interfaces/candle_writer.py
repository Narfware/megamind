from abc import ABC, abstractmethod

from megamind.domain.candle import Candles


class CandleWriter(ABC):
    @abstractmethod
    def write(self, candles: Candles) -> None:
        """Guarda las velas en orden cronológico."""
