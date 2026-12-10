import math
from abc import ABC, abstractmethod

from megamind.domain.candle import Candle
from megamind.domain.side import Side


class StopRules(ABC):
    """Geometría de un stop según el lado: hacia dónde protege y cuándo salta.

    Un largo se protege por debajo y sale si el mínimo llega al stop. Un corto se
    protege por encima y sale si el máximo llega. Ver docs/backtesting.md.
    """

    @property
    @abstractmethod
    def unset_level(self) -> float:
        """Nivel de un stop que no existe: nunca se alcanza."""

    @abstractmethod
    def fixed_level(self, entry_price: float, rate: float) -> float:
        """Stop fijo: `rate` desde la entrada, en contra de la posición."""

    @abstractmethod
    def trailing_level(self, best: float, distance: float) -> float:
        """Stop dinámico: `distance` desde el extremo favorable alcanzado."""

    @abstractmethod
    def is_tighter(self, candidate: float, level: float) -> bool:
        """Si `candidate` está más cerca del precio que `level`."""

    @abstractmethod
    def is_hit(self, candle: Candle, level: float) -> bool:
        """Si el extremo adverso de la vela toca el nivel."""

    @abstractmethod
    def exit_price(self, candle: Candle, level: float) -> float:
        """Precio de salida: el nivel, o la apertura si la vela ya abre más allá."""

    @abstractmethod
    def best_extreme(self, best: float, candle: Candle) -> float:
        """Extremo favorable tras una vela ya ejecutada: máximo o mínimo."""


class LongStopRules(StopRules):
    @property
    def unset_level(self) -> float:
        return -math.inf

    def fixed_level(self, entry_price: float, rate: float) -> float:
        return entry_price * (1 - rate)

    def trailing_level(self, best: float, distance: float) -> float:
        return best - distance

    def is_tighter(self, candidate: float, level: float) -> bool:
        return candidate > level

    def is_hit(self, candle: Candle, level: float) -> bool:
        return candle.low <= level

    def exit_price(self, candle: Candle, level: float) -> float:
        return min(candle.open, level)

    def best_extreme(self, best: float, candle: Candle) -> float:
        return max(best, candle.high)


class ShortStopRules(StopRules):
    @property
    def unset_level(self) -> float:
        return math.inf

    def fixed_level(self, entry_price: float, rate: float) -> float:
        return entry_price * (1 + rate)

    def trailing_level(self, best: float, distance: float) -> float:
        return best + distance

    def is_tighter(self, candidate: float, level: float) -> bool:
        return candidate < level

    def is_hit(self, candle: Candle, level: float) -> bool:
        return candle.high >= level

    def exit_price(self, candle: Candle, level: float) -> float:
        return max(candle.open, level)

    def best_extreme(self, best: float, candle: Candle) -> float:
        return min(best, candle.low)


_RULES: dict[Side, StopRules] = {
    Side.LONG: LongStopRules(),
    Side.SHORT: ShortStopRules(),
}


def stop_rules_for(side: Side) -> StopRules:
    return _RULES[side]
