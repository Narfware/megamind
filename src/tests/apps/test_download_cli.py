from datetime import datetime, timedelta
from pathlib import Path

import pytest

from megamind.apps.download import main
from megamind.infrastructure.csv_candle_source import CsvCandleSource
from tests.fake_binance import FakeBinance, kline

START = datetime(2024, 1, 1)
HOUR = timedelta(hours=1)


def _argv(
    base_url: str,
    out: Path,
    *,
    timeframe: str = "1h",
    start: str = "2024-01-01",
    end: str = "2024-01-02",
    pair: str | None = None,
) -> list[str]:
    argv = ["--base-url", base_url, "--timeframe", timeframe]
    argv += ["--from", start, "--to", end, "--out", str(out)]
    if pair is not None:
        argv += ["--pair", pair]
    return argv


class TestDownloadCli:
    def test_saves_the_candles_of_the_range_to_a_csv_file(
        self, tmp_path: Path, binance: FakeBinance, capsys: pytest.CaptureFixture[str]
    ) -> None:
        binance.klines = [kline(START + HOUR * i) for i in range(48)]
        out = tmp_path / "btc_1h.csv"

        exit_code = main(_argv(binance.base_url, out))

        assert exit_code == 0
        assert "Guardadas 24 velas de BTCUSDT 1h" in capsys.readouterr().out
        assert len(CsvCandleSource(out).load()) == 24

    def test_accepts_dates_in_utc_written_with_z(
        self, tmp_path: Path, binance: FakeBinance
    ) -> None:
        binance.klines = [kline(START + HOUR * i) for i in range(48)]
        out = tmp_path / "btc_1h.csv"

        exit_code = main(
            _argv(
                binance.base_url,
                out,
                start="2024-01-01T00:00:00Z",
                end="2024-01-02T00:00:00Z",
            )
        )

        assert exit_code == 0
        assert len(CsvCandleSource(out).load()) == 24

    def test_reports_an_unknown_pair_and_writes_no_file(
        self, tmp_path: Path, binance: FakeBinance, capsys: pytest.CaptureFixture[str]
    ) -> None:
        out = tmp_path / "btc_1h.csv"

        exit_code = main(_argv(binance.base_url, out, pair="FOOBAR"))

        assert exit_code == 1
        assert "no existe" in capsys.readouterr().err
        assert not out.exists()

    def test_reports_gaps_and_writes_no_file_on_1h(
        self, tmp_path: Path, binance: FakeBinance, capsys: pytest.CaptureFixture[str]
    ) -> None:
        binance.klines = [kline(START + HOUR * i) for i in range(24) if i != 10]
        out = tmp_path / "btc_1h.csv"

        exit_code = main(_argv(binance.base_url, out))

        assert exit_code == 1
        assert "huecos" in capsys.readouterr().err
        assert not out.exists()

    def test_reports_gaps_and_writes_no_file_on_4h(
        self, tmp_path: Path, binance: FakeBinance, capsys: pytest.CaptureFixture[str]
    ) -> None:
        # Velas de 4h con la de las 08:00 ausente
        binance.klines = [kline(START + timedelta(hours=h)) for h in (0, 4, 12, 16, 20)]
        out = tmp_path / "btc_4h.csv"

        exit_code = main(_argv(binance.base_url, out, timeframe="4h", end="2024-01-02"))

        assert exit_code == 1
        assert "2024-01-01T04:00:00 -> 2024-01-01T12:00:00" in (capsys.readouterr().err)
        assert not out.exists()

    def test_reports_exchange_errors_without_a_traceback(
        self, tmp_path: Path, binance: FakeBinance, capsys: pytest.CaptureFixture[str]
    ) -> None:
        binance.failure = (429, b'{"code":-1003,"msg":"Too many requests."}')
        out = tmp_path / "btc_1h.csv"

        exit_code = main(_argv(binance.base_url, out))

        captured = capsys.readouterr()
        assert exit_code == 1
        assert "429" in captured.err
        assert "Traceback" not in captured.err
        assert not out.exists()

    def test_rejects_a_range_whose_start_is_not_before_its_end(
        self, tmp_path: Path, binance: FakeBinance, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as error:
            main(
                _argv(
                    binance.base_url,
                    tmp_path / "btc_1h.csv",
                    start="2024-01-02",
                    end="2024-01-01",
                )
            )

        assert error.value.code == 2
        assert "anterior a --to" in capsys.readouterr().err
        assert binance.requests == []

    def test_rejects_dates_with_a_timezone_other_than_utc(
        self, tmp_path: Path, binance: FakeBinance, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as error:
            main(
                _argv(
                    binance.base_url,
                    tmp_path / "btc_1h.csv",
                    start="2024-01-01T00:00:00+02:00",
                )
            )

        assert error.value.code == 2
        assert "UTC" in capsys.readouterr().err
        assert binance.requests == []
