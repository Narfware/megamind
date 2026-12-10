from abc import ABC, abstractmethod


class Position(ABC):
    """Posición abierta de un activo: cuánto vale y cuánto se recupera al cerrarla."""

    @abstractmethod
    def is_open(self) -> bool:
        """Si hay una posición abierta."""

    @abstractmethod
    def equity(self, price: float) -> float:
        """Valor de la posición a ese precio, sin comisión de salida."""

    @abstractmethod
    def settle(self, price: float) -> float:
        """Caja que se recupera al cerrar a ese precio, neta de comisión de salida."""


class NoPosition(Position):
    """Sin posición: la caja libre es todo el capital."""

    def is_open(self) -> bool:
        return False

    def equity(self, price: float) -> float:
        return 0.0

    def settle(self, price: float) -> float:
        return 0.0


class LongPosition(Position):
    """Largo: las unidades valen su precio de mercado."""

    def __init__(self, units: float, fee_rate: float) -> None:
        self._units = units
        self._fee_rate = fee_rate

    def is_open(self) -> bool:
        return True

    def equity(self, price: float) -> float:
        return self._units * price

    def settle(self, price: float) -> float:
        return self._units * price * (1 - self._fee_rate)


class ShortPosition(Position):
    """Corto a 1x: se vendieron unidades a la entrada y se recompran al cerrar.

    La garantía neta, lo que valían las unidades a la entrada, es la inversión menos
    la comisión de entrada. Gana `unidades * (entrada - precio)`. Ver
    docs/backtesting.md.
    """

    def __init__(self, units: float, entry_price: float, fee_rate: float) -> None:
        self._units = units
        self._entry_price = entry_price
        self._fee_rate = fee_rate

    def is_open(self) -> bool:
        return True

    def equity(self, price: float) -> float:
        margin = self._units * self._entry_price
        return margin + self._units * (self._entry_price - price)

    def settle(self, price: float) -> float:
        exit_fee = self._units * price * self._fee_rate
        return max(0.0, self.equity(price) - exit_fee)
