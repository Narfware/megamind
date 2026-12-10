import math
from abc import ABC, abstractmethod

from megamind.domain.side import Side


class Position(ABC):
    """Posición abierta de un activo: cuánto vale y cuánto se recupera al cerrarla."""

    @abstractmethod
    def side(self) -> Side | None:
        """Lado de la posición, o None si no hay ninguna."""

    @abstractmethod
    def equity(self, price: float) -> float:
        """Valor de la posición a ese precio, sin comisión de salida."""

    @abstractmethod
    def settle(self, price: float) -> float:
        """Caja que se recupera al cerrar a ese precio, neta de comisión de salida."""

    @abstractmethod
    def pay_funding(self, price: float) -> None:
        """Cobra la financiación de una vela abierta a ese precio de apertura."""

    @abstractmethod
    def liquidation_price(self) -> float:
        """Precio al que la posición se liquida, o -inf si nunca se liquida."""


class NoPosition(Position):
    """Sin posición: la caja libre es todo el capital."""

    def side(self) -> Side | None:
        return None

    def equity(self, price: float) -> float:
        return 0.0

    def settle(self, price: float) -> float:
        return 0.0

    def pay_funding(self, price: float) -> None:
        """Sin posición no hay financiación que cobrar."""

    def liquidation_price(self) -> float:
        return -math.inf


class LongPosition(Position):
    """Largo: las unidades valen su precio de mercado."""

    def __init__(self, units: float, fee_rate: float) -> None:
        self._units = units
        self._fee_rate = fee_rate

    def side(self) -> Side | None:
        return Side.LONG

    def equity(self, price: float) -> float:
        return self._units * price

    def settle(self, price: float) -> float:
        return self._units * price * (1 - self._fee_rate)

    def pay_funding(self, price: float) -> None:
        """Un largo no paga financiación."""

    def liquidation_price(self) -> float:
        """Un largo a 1x pierde como mucho la inversión: no se liquida."""
        return -math.inf


class ShortPosition(Position):
    """Corto a 1x: se vendieron unidades a la entrada y se recompran al cerrar.

    La garantía neta, lo que valían las unidades a la entrada, es la inversión menos
    la comisión de entrada. Gana `unidades * (entrada - precio)`. La financiación sale
    de esa garantía, no de la caja libre: con 1x y toda la caja invertida, la caja
    libre es 0 y no podría pagarla. Ver docs/backtesting.md.
    """

    def __init__(
        self, units: float, entry_price: float, fee_rate: float, funding_rate: float
    ) -> None:
        self._units = units
        self._entry_price = entry_price
        self._fee_rate = fee_rate
        self._funding_rate = funding_rate
        self._funding_paid = 0.0

    def side(self) -> Side | None:
        return Side.SHORT

    def equity(self, price: float) -> float:
        margin = self._units * self._entry_price - self._funding_paid
        return margin + self._units * (self._entry_price - price)

    def settle(self, price: float) -> float:
        exit_fee = self._units * price * self._fee_rate
        return max(0.0, self.equity(price) - exit_fee)

    def pay_funding(self, price: float) -> None:
        self._funding_paid += self._funding_rate * self._units * price

    def liquidation_price(self) -> float:
        """Precio en que se agota la garantía restante: entrada + garantía/unidades."""
        remaining_margin = self._units * self._entry_price - self._funding_paid
        return self._entry_price + remaining_margin / self._units
