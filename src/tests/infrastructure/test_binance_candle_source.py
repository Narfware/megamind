from datetime import datetime, timedelta

import pytest

from megamind.domain.candle import Candle
from megamind.domain.errors import CandleGaps, NoCandlesFound
from megamind.infrastructure.binance_candle_source import BinanceCandleSource
from tests.fake_binance import FakeBinance, kline

START = datetime(2024, 1, 1)
HOUR = timedelta(hours=1)


class TestBinanceCandleSource:
    def test_pages_through_a_long_range_without_duplicates(
        self, binance: FakeBinance
    ) -> None:
        binance.klines = [kline(START + HOUR * i) for i in range(2500)]
        source = BinanceCandleSource(
            binance.base_url, "BTCUSDT", "1h", START, START + timedelta(days=105)
        )

        candles = source.load()

        assert [candle.timestamp for candle in candles] == [
            START + HOUR * i for i in range(2500)
        ]
        # Tres páginas con datos y una cuarta vacía que termina la descarga
        assert len(binance.requests) == 4

    def test_asks_for_the_symbol_interval_and_range_with_the_page_limit(
        self, binance: FakeBinance
    ) -> None:
        binance.klines = [kline(START)]
        source = BinanceCandleSource(
            binance.base_url, "BTCUSDT", "4h", START, START + timedelta(days=1)
        )

        source.load()

        shared = {"symbol": "BTCUSDT", "interval": "4h", "endTime": "1704153599999"}
        assert binance.requests == [
            {**shared, "startTime": "1704067200000", "limit": "1000"},
            # Tras la vela, se pide desde su openTime + 1 ms y llega una página vacía
            {**shared, "startTime": "1704067200001", "limit": "1000"},
        ]

    def test_keeps_only_the_candles_before_the_end_of_the_range(
        self, binance: FakeBinance
    ) -> None:
        binance.klines = [kline(START + HOUR * i) for i in range(72)]
        source = BinanceCandleSource(
            binance.base_url, "BTCUSDT", "1h", START, START + timedelta(days=1)
        )

        candles = source.load()

        assert [candle.timestamp for candle in candles] == [
            START + HOUR * i for i in range(24)
        ]

    def test_reads_prices_as_floats_and_open_time_as_naive_utc(
        self, binance: FakeBinance
    ) -> None:
        binance.klines = [kline(START)]
        source = BinanceCandleSource(
            binance.base_url, "BTCUSDT", "1h", START, START + HOUR
        )

        candles = source.load()

        assert list(candles) == [Candle(START, 99.5, 102.0, 97.0, 100.0, 1000.0)]

    def test_raises_no_candles_found_when_the_range_has_no_data(
        self, binance: FakeBinance
    ) -> None:
        binance.klines = [kline(START)]
        source = BinanceCandleSource(
            binance.base_url,
            "BTCUSDT",
            "1h",
            START + timedelta(days=10),
            START + timedelta(days=11),
        )

        with pytest.raises(NoCandlesFound):
            source.load()

    def test_raises_no_candles_found_when_the_symbol_does_not_exist(
        self, binance: FakeBinance
    ) -> None:
        binance.klines = [kline(START)]
        source = BinanceCandleSource(
            binance.base_url, "FOOBAR", "1h", START, START + timedelta(days=1)
        )

        with pytest.raises(NoCandlesFound, match="FOOBAR"):
            source.load()

    def test_raises_candle_gaps_listing_the_missing_hours(
        self, binance: FakeBinance
    ) -> None:
        binance.klines = [kline(START + HOUR * i) for i in range(10) if i != 4]
        source = BinanceCandleSource(
            binance.base_url, "BTCUSDT", "1h", START, START + timedelta(hours=10)
        )

        with pytest.raises(
            CandleGaps, match=r"2024-01-01T03:00:00 -> 2024-01-01T05:00:00"
        ):
            source.load()
