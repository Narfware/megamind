from abc import ABC, abstractmethod

from megamind.domain.candle import Candles


class CandleSource(ABC):
    @abstractmethod
    def load(self) -> Candles:
        """Velas históricas en orden cronológico."""
