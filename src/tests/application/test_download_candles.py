from datetime import datetime

import pytest

from megamind.application.download_candles import DownloadCandles
from megamind.domain.candle import Candles
from megamind.domain.errors import CandleGaps
from megamind.domain.interfaces.candle_source import CandleSource
from megamind.domain.interfaces.candle_writer import CandleWriter
from tests.domain.candles_mother import CandlesMother


class StubSource(CandleSource):
    def __init__(self, candles: Candles) -> None:
        self._candles = candles

    def load(self) -> Candles:
        return self._candles


class FailingSource(CandleSource):
    def __init__(self, error: Exception) -> None:
        self._error = error

    def load(self) -> Candles:
        raise self._error


class RecordingWriter(CandleWriter):
    def __init__(self) -> None:
        self.written: list[Candles] = []

    def write(self, candles: Candles) -> None:
        self.written.append(candles)


class TestDownloadCandles:
    def test_saves_the_candles_the_source_loads(self) -> None:
        candles = CandlesMother.rising(count=3)
        writer = RecordingWriter()

        result = DownloadCandles(StubSource(candles), writer).run()

        assert result == candles
        assert writer.written == [candles]

    def test_writes_nothing_when_the_source_finds_gaps(self) -> None:
        gap = (datetime(2024, 1, 1, 0), datetime(2024, 1, 1, 2))
        writer = RecordingWriter()

        with pytest.raises(CandleGaps):
            DownloadCandles(FailingSource(CandleGaps([gap])), writer).run()

        assert writer.written == []
