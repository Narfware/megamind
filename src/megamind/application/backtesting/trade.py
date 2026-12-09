from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class Trade:
    entry_time: datetime
    exit_time: datetime
    entry_price: float
    exit_price: float
    return_rate: float  # Neto de comisiones

    def is_winner(self) -> bool:
        return self.return_rate > 0
