from datetime import datetime
from pathlib import Path

import pytest

from megamind.domain.candle import Candle
from megamind.domain.errors import InvalidCandle, UnorderedCandles
from megamind.infrastructure.csv_candle_source import CsvCandleSource

HEADER = "timestamp,open,high,low,close,volume\n"


class TestCsvCandleSource:
    def test_loads_the_candles_in_order(self, tmp_path: Path) -> None:
        path = self._csv(
            tmp_path,
            "2024-01-01T00:00:00,10,12,9,11,500\n2024-01-01T01:00:00,11,13,10,12,600\n",
        )

        candles = CsvCandleSource(path).load()

        assert list(candles) == [
            Candle(datetime(2024, 1, 1, 0), 10, 12, 9, 11, 500),
            Candle(datetime(2024, 1, 1, 1), 11, 13, 10, 12, 600),
        ]

    def test_rejects_a_candle_whose_close_is_outside_its_range(
        self, tmp_path: Path
    ) -> None:
        path = self._csv(tmp_path, "2024-01-01T00:00:00,10,12,9,15,500\n")

        with pytest.raises(InvalidCandle):
            CsvCandleSource(path).load()

    def test_rejects_candles_that_are_not_in_chronological_order(
        self, tmp_path: Path
    ) -> None:
        path = self._csv(
            tmp_path,
            "2024-01-01T01:00:00,10,12,9,11,500\n2024-01-01T00:00:00,11,13,10,12,600\n",
        )

        with pytest.raises(UnorderedCandles):
            CsvCandleSource(path).load()

    @staticmethod
    def _csv(directory: Path, rows: str) -> Path:
        path = directory / "candles.csv"
        path.write_text(HEADER + rows)
        return path
