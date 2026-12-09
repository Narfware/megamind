from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import datetime

from megamind.domain.errors import InsufficientCandles, InvalidCandle, UnorderedCandles


@dataclass(frozen=True)
class Candle:
    timestamp: datetime
    open: float
    high: float
    low: float
    close: float
    volume: float

    def __post_init__(self) -> None:
        if self.low > self.high:
            raise InvalidCandle(f"low {self.low} es mayor que high {self.high}")
        if not self.low <= self.open <= self.high:
            raise InvalidCandle(f"open {self.open} fuera del rango de la vela")
        if not self.low <= self.close <= self.high:
            raise InvalidCandle(f"close {self.close} fuera del rango de la vela")


class Candles:
    def __init__(self, items: Iterable[Candle]) -> None:
        self._items = tuple(items)
        self._ensure_chronological()

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[Candle]:
        return iter(self._items)

    def __getitem__(self, index: int) -> Candle:
        return self._items[index]

    def last(self) -> Candle:
        return self._items[-1]

    def up_to(self, index: int) -> "Candles":
        """Las velas hasta la de la posición `index`, incluida. Nunca el futuro."""
        return Candles(self._items[: index + 1])

    def require(self, minimum: int) -> None:
        if len(self) < minimum:
            raise InsufficientCandles(required=minimum, received=len(self))

    def closes(self) -> list[float]:
        return [candle.close for candle in self._items]

    def highs(self) -> list[float]:
        return [candle.high for candle in self._items]

    def lows(self) -> list[float]:
        return [candle.low for candle in self._items]

    def timestamps(self) -> list[datetime]:
        return [candle.timestamp for candle in self._items]

    def _ensure_chronological(self) -> None:
        for previous, current in zip(self._items, self._items[1:], strict=False):
            if current.timestamp <= previous.timestamp:
                raise UnorderedCandles(
                    f"{current.timestamp} no va después de {previous.timestamp}"
                )
