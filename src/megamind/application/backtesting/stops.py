import math
from abc import ABC, abstractmethod
from dataclasses import dataclass

from megamind.application.backtesting.trade import ExitReason
from megamind.domain.candle import Candle

# Sin stop, el nivel queda por debajo de cualquier precio: nunca se alcanza
NO_LEVEL = -math.inf


@dataclass(frozen=True)
class Exit:
    price: float
    reason: ExitReason


class Stop(ABC):
    """Nivel que protege una posición larga. Ver docs/backtesting.md."""

    @property
    @abstractmethod
    def level(self) -> float:
        """Precio del stop, o `NO_LEVEL` si no hay."""

    @property
    @abstractmethod
    def reason(self) -> ExitReason:
        """Motivo con el que se registra la operación si el stop salta."""

    @abstractmethod
    def update(self, atr: float | None) -> None:
        """Recalcula el nivel con el ATR de la vela de decisión."""

    @abstractmethod
    def observe(self, candle: Candle) -> None:
        """Registra una vela ya ejecutada, nunca la que se evalúa."""

    def exit_for(self, candle: Candle) -> Exit | None:
        """Salida si el mínimo de la vela toca el stop: a la apertura si hubo hueco."""
        if candle.low > self.level:
            return None
        return Exit(min(candle.open, self.level), self.reason)


class FixedStop(Stop):
    """Nivel fijo. `FixedStop(NO_LEVEL)` es la ausencia de stop."""

    def __init__(self, level: float) -> None:
        self._level = level

    @property
    def level(self) -> float:
        return self._level

    @property
    def reason(self) -> ExitReason:
        return ExitReason.STOP_LOSS

    def update(self, atr: float | None) -> None:
        """Un nivel fijo no depende del ATR."""

    def observe(self, candle: Candle) -> None:
        """Un nivel fijo no depende de los máximos."""


class TrailingStop(Stop):
    """Stop que sigue al máximo alcanzado, `multiplier` ATR por debajo.

    Solo sube: nunca baja. Si al comprar aún no hay ATR, no hay stop hasta que
    lo haya. Ver docs/backtesting.md.
    """

    def __init__(
        self, multiplier: float, entry_price: float, atr: float | None
    ) -> None:
        self._multiplier = multiplier
        self._peak = entry_price
        self._level = NO_LEVEL
        self.update(atr)

    @property
    def level(self) -> float:
        return self._level

    @property
    def reason(self) -> ExitReason:
        return ExitReason.TRAILING_STOP

    def update(self, atr: float | None) -> None:
        """Sube el stop al máximo menos `multiplier` ATR, si queda más alto."""
        if atr is None:
            return
        candidate = self._peak - self._multiplier * atr
        if candidate <= self._level:
            return
        self._level = candidate

    def observe(self, candle: Candle) -> None:
        """Registra el máximo de una vela ya ejecutada, nunca de la que se evalúa."""
        self._peak = max(self._peak, candle.high)
