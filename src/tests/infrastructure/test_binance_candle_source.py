from datetime import datetime, timedelta

import pytest

from megamind.domain.candle import Candle
from megamind.domain.errors import CandleGaps, ExchangeUnavailable, NoCandlesFound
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

    def test_loads_daily_candles_and_reports_a_missing_day(
        self, binance: FakeBinance
    ) -> None:
        day = timedelta(days=1)
        binance.klines = [kline(START + day * i) for i in range(5) if i != 2]
        source = BinanceCandleSource(
            binance.base_url, "BTCUSDT", "1d", START, START + day * 5
        )

        with pytest.raises(
            CandleGaps, match=r"2024-01-02T00:00:00 -> 2024-01-04T00:00:00"
        ):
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

    def test_raises_candle_gaps_when_the_range_starts_before_the_first_candle(
        self, binance: FakeBinance
    ) -> None:
        binance.klines = [kline(START + HOUR * i) for i in range(2, 6)]
        source = BinanceCandleSource(
            binance.base_url, "BTCUSDT", "1h", START, START + timedelta(hours=6)
        )

        with pytest.raises(CandleGaps) as error:
            source.load()

        assert str(error.value) == (
            "Hay huecos en las velas: 2024-01-01T00:00:00 -> 2024-01-01T02:00:00"
        )

    def test_checks_gaps_with_the_step_of_the_interval(
        self, binance: FakeBinance
    ) -> None:
        # Velas de 4h a las 00:00, 04:00 y 12:00: solo falta la de 08:00
        binance.klines = [kline(START + timedelta(hours=h)) for h in (0, 4, 12)]
        source = BinanceCandleSource(
            binance.base_url, "BTCUSDT", "4h", START, START + timedelta(hours=16)
        )

        with pytest.raises(CandleGaps) as error:
            source.load()

        assert str(error.value) == (
            "Hay huecos en las velas: 2024-01-01T04:00:00 -> 2024-01-01T12:00:00"
        )

    def test_accepts_a_start_that_is_not_aligned_to_the_interval(
        self, binance: FakeBinance
    ) -> None:
        # Con start a las 01:00 y velas de 4h, la primera esperada es la de las 04:00
        binance.klines = [kline(START + timedelta(hours=h)) for h in (4, 8, 12)]
        source = BinanceCandleSource(
            binance.base_url,
            "BTCUSDT",
            "4h",
            START + timedelta(hours=1),
            START + timedelta(hours=13),
        )

        candles = source.load()

        assert len(candles) == 3

    def test_raises_candle_gaps_when_the_first_candle_is_late_for_an_unaligned_start(
        self, binance: FakeBinance
    ) -> None:
        binance.klines = [kline(START + timedelta(hours=h)) for h in (8, 12)]
        source = BinanceCandleSource(
            binance.base_url,
            "BTCUSDT",
            "4h",
            START + timedelta(hours=1),
            START + timedelta(hours=13),
        )

        with pytest.raises(CandleGaps) as error:
            source.load()

        assert str(error.value) == (
            "Hay huecos en las velas: 2024-01-01T04:00:00 -> 2024-01-01T08:00:00"
        )


class TestBinanceCandleSourceErrors:
    def test_raises_exchange_unavailable_with_the_code_when_rate_limited(
        self, binance: FakeBinance
    ) -> None:
        binance.failure = (429, b'{"code":-1003,"msg":"Too many requests."}')
        source = BinanceCandleSource(
            binance.base_url, "BTCUSDT", "1h", START, START + HOUR
        )

        with pytest.raises(ExchangeUnavailable, match="429"):
            source.load()

    def test_raises_exchange_unavailable_with_the_code_on_server_errors(
        self, binance: FakeBinance
    ) -> None:
        binance.failure = (503, b"<html>Service Unavailable</html>")
        source = BinanceCandleSource(
            binance.base_url, "BTCUSDT", "1h", START, START + HOUR
        )

        with pytest.raises(ExchangeUnavailable, match="503"):
            source.load()

    def test_raises_exchange_unavailable_when_a_400_body_is_not_json(
        self, binance: FakeBinance
    ) -> None:
        binance.failure = (400, b"<html>Bad Request</html>")
        source = BinanceCandleSource(
            binance.base_url, "BTCUSDT", "1h", START, START + HOUR
        )

        with pytest.raises(ExchangeUnavailable, match="400"):
            source.load()

    def test_raises_exchange_unavailable_when_the_connection_fails(self) -> None:
        # Puerto 1 de loopback: nadie escucha ahí, así que la conexión se rechaza
        source = BinanceCandleSource(
            "http://127.0.0.1:1", "BTCUSDT", "1h", START, START + HOUR
        )

        with pytest.raises(ExchangeUnavailable):
            source.load()
