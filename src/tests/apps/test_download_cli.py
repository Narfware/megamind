from datetime import datetime, timedelta
from pathlib import Path

import pytest

from megamind.apps.download import main
from megamind.infrastructure.csv_candle_source import CsvCandleSource
from tests.fake_binance import FakeBinance, kline

START = datetime(2024, 1, 1)


def test_saves_the_candles_of_the_range_to_a_csv_file(
    tmp_path: Path, binance: FakeBinance, capsys: pytest.CaptureFixture[str]
) -> None:
    binance.klines = [kline(START + timedelta(hours=i)) for i in range(48)]
    out = tmp_path / "btc_1h.csv"

    exit_code = main(
        [
            "--base-url",
            binance.base_url,
            "--timeframe",
            "1h",
            "--from",
            "2024-01-01",
            "--to",
            "2024-01-02",
            "--out",
            str(out),
        ]
    )

    assert exit_code == 0
    assert "Guardadas 24 velas de BTCUSDT 1h" in capsys.readouterr().out
    assert len(CsvCandleSource(out).load()) == 24


def test_reports_an_unknown_pair_and_writes_no_file(
    tmp_path: Path, binance: FakeBinance, capsys: pytest.CaptureFixture[str]
) -> None:
    out = tmp_path / "btc_1h.csv"

    exit_code = main(
        [
            "--base-url",
            binance.base_url,
            "--pair",
            "FOOBAR",
            "--timeframe",
            "1h",
            "--from",
            "2024-01-01",
            "--to",
            "2024-01-02",
            "--out",
            str(out),
        ]
    )

    assert exit_code == 1
    assert "no existe" in capsys.readouterr().err
    assert not out.exists()
