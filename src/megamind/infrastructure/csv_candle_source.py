import csv
from datetime import datetime
from pathlib import Path

from megamind.domain.candle import Candle, Candles
from megamind.domain.interfaces.candle_source import CandleSource


class CsvCandleSource(CandleSource):
    """Lee `timestamp,open,high,low,close,volume` con el timestamp en ISO 8601."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def load(self) -> Candles:
        with self._path.open(newline="") as file:
            return Candles(self._candle(row) for row in csv.DictReader(file))

    @staticmethod
    def _candle(row: dict[str, str]) -> Candle:
        return Candle(
            timestamp=datetime.fromisoformat(row["timestamp"]),
            open=float(row["open"]),
            high=float(row["high"]),
            low=float(row["low"]),
            close=float(row["close"]),
            volume=float(row["volume"]),
        )
