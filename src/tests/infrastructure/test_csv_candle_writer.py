from pathlib import Path

from megamind.infrastructure.csv_candle_source import CsvCandleSource
from megamind.infrastructure.csv_candle_writer import CsvCandleWriter
from tests.domain.candles_mother import CandlesMother


class TestCsvCandleWriter:
    def test_writes_a_file_that_csv_candle_source_reads_back(
        self, tmp_path: Path
    ) -> None:
        path = tmp_path / "candles.csv"
        candles = CandlesMother.rising(count=3)

        CsvCandleWriter(path).write(candles)

        assert list(CsvCandleSource(path).load()) == list(candles)

    def test_writes_a_header_and_iso_timestamps(self, tmp_path: Path) -> None:
        path = tmp_path / "candles.csv"

        CsvCandleWriter(path).write(CandlesMother.flat(count=1))

        assert path.read_text() == (
            "timestamp,open,high,low,close,volume\n"
            "2024-01-01T00:00:00,99.5,102.0,97.0,100.0,1000\n"
        )
