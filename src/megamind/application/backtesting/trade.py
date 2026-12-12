from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum

from megamind.domain.side import Side


class ExitReason(StrEnum):
    SIGNAL = "signal"
    STOP_LOSS = "stop_loss"
    TRAILING_STOP = "trailing_stop"
    END_OF_DATA = "end_of_data"
    LIQUIDATION = "liquidation"


@dataclass(frozen=True)
class Trade:
    side: Side
    entry_time: datetime
    exit_time: datetime
    entry_price: float
    exit_price: float
    return_rate: float  # Neto de comisiones, sobre el capital invertido
    fees: float  # Comisiones de entrada y salida, sobre el capital invertido
    exit_reason: ExitReason

    def is_winner(self) -> bool:
        return self.return_rate > 0
