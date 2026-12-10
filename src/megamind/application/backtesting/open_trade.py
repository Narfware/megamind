from dataclasses import dataclass
from datetime import datetime

from megamind.application.backtesting.stops import Exit, Stop
from megamind.application.backtesting.trade import ExitReason, Trade
from megamind.domain.candle import Candle
from megamind.domain.interfaces.strategy import Operation
from megamind.domain.side import Side

# Señal que abre cada lado: tras un stop de ese lado, no se vuelve a abrir con ella
_ENTRY_SIGNAL: dict[Side, Operation] = {
    Side.LONG: Operation.BUY,
    Side.SHORT: Operation.SELL,
}


@dataclass(frozen=True)
class Entry:
    side: Side
    time: datetime
    price: float
    invested: float


class OpenTrade:
    """Operación abierta: cómo entró y el stop que la protege."""

    def __init__(self, entry: Entry, stop: Stop) -> None:
        self._entry = entry
        self._stop = stop

    def reentry_signal(self) -> Operation:
        return _ENTRY_SIGNAL[self._entry.side]

    def update_stop(self, atr: float | None) -> None:
        self._stop.update(atr)

    def observe(self, candle: Candle) -> None:
        self._stop.observe(candle)

    def exit_for(self, candle: Candle, liquidation_price: float) -> Exit | None:
        return self._stop.exit_for(candle, liquidation_price)

    def close(
        self, time: datetime, price: float, reason: ExitReason, proceeds: float
    ) -> Trade:
        return Trade(
            side=self._entry.side,
            entry_time=self._entry.time,
            exit_time=time,
            entry_price=self._entry.price,
            exit_price=price,
            return_rate=proceeds / self._entry.invested - 1,
            exit_reason=reason,
        )
