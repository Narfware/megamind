import csv
from pathlib import Path

from megamind.domain.candle import Candle, Candles
from megamind.domain.interfaces.candle_writer import CandleWriter

HEADER = ["timestamp", "open", "high", "low", "close", "volume"]


class CsvCandleWriter(CandleWriter):
    """Escribe las velas en el formato que lee `CsvCandleSource`."""

    def __init__(self, path: Path) -> None:
        self._path = path

    def write(self, candles: Candles) -> None:
        with self._path.open("w", newline="") as file:
            writer = csv.writer(file)
            writer.writerow(HEADER)
            writer.writerows(self._row(candle) for candle in candles)

    @staticmethod
    def _row(candle: Candle) -> list[str | float]:
        return [
            candle.timestamp.isoformat(),
            candle.open,
            candle.high,
            candle.low,
            candle.close,
            candle.volume,
        ]
