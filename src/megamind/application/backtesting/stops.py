from abc import ABC, abstractmethod
from dataclasses import dataclass

from megamind.application.backtesting.trade import ExitReason
from megamind.domain.candle import Candle
from megamind.domain.stop_rules import StopRules


@dataclass(frozen=True)
class Exit:
    price: float
    reason: ExitReason


class Stop(ABC):
    """Nivel que protege una posición. Ver docs/backtesting.md."""

    def __init__(self, rules: StopRules) -> None:
        self._rules = rules

    @property
    @abstractmethod
    def level(self) -> float:
        """Precio del stop, o `rules.unset_level` si no hay."""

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
        """Salida si el extremo adverso de la vela toca el stop: a la apertura si
        hubo hueco."""
        if not self._rules.is_hit(candle, self.level):
            return None
        return Exit(self._rules.exit_price(candle, self.level), self.reason)


class FixedStop(Stop):
    """Nivel fijo. `FixedStop(rules, rules.unset_level)` es la ausencia de stop."""

    def __init__(self, rules: StopRules, level: float) -> None:
        super().__init__(rules)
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
        """Un nivel fijo no depende de los extremos de las velas."""


class TrailingStop(Stop):
    """Stop que sigue al extremo favorable alcanzado, `multiplier` ATR por detrás.

    Solo se acerca al precio: nunca se aleja. Si al abrir aún no hay ATR, no hay stop
    hasta que lo haya. Ver docs/backtesting.md.
    """

    def __init__(
        self,
        rules: StopRules,
        multiplier: float,
        entry_price: float,
        atr: float | None,
    ) -> None:
        super().__init__(rules)
        self._multiplier = multiplier
        self._best = entry_price
        self._level = rules.unset_level
        self.update(atr)

    @property
    def level(self) -> float:
        return self._level

    @property
    def reason(self) -> ExitReason:
        return ExitReason.TRAILING_STOP

    def update(self, atr: float | None) -> None:
        """Lleva el stop al extremo menos `multiplier` ATR, si queda más cerca."""
        if atr is None:
            return
        candidate = self._rules.trailing_level(self._best, self._multiplier * atr)
        if not self._rules.is_tighter(candidate, self._level):
            return
        self._level = candidate

    def observe(self, candle: Candle) -> None:
        """Registra el extremo de una vela ya ejecutada, nunca de la que se evalúa."""
        self._best = self._rules.best_extreme(self._best, candle)
