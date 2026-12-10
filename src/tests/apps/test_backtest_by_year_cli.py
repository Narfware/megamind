from datetime import datetime, timedelta
from pathlib import Path

import pytest

from megamind.apps.backtest import main
from megamind.domain.candle import Candle, Candles
from tests.apps.write_candles_csv import write_candles_csv


def candles_crossing_new_year() -> Candles:
    # Del 1/12/2023 al 9/02/2024, una vela al día subiendo
    start = datetime(2023, 12, 1)
    return Candles(
        Candle(
            timestamp=start + timedelta(days=index),
            open=100 + index,
            high=101 + index,
            low=99 + index,
            close=100 + index,
            volume=1000,
        )
        for index in range(70)
    )


class TestByYearOption:
    def test_prints_a_yearly_table_per_strategy_when_by_year_is_given(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(tmp_path / "candles.csv", candles_crossing_new_year())

        exit_code = main(["--csv", str(path), "--strategy", "sma-cross", "--by-year"])

        output = capsys.readouterr().out
        assert exit_code == 0
        assert "Año" in output
        assert "2023 (parcial)" in output
        assert "2024 (parcial)" in output

    def test_prints_no_yearly_table_without_by_year(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(tmp_path / "candles.csv", candles_crossing_new_year())

        exit_code = main(["--csv", str(path), "--strategy", "sma-cross"])

        output = capsys.readouterr().out
        assert exit_code == 0
        assert "Año" not in output
        assert "(parcial)" not in output

    def test_exits_with_usage_error_when_it_is_combined_with_split(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(tmp_path / "candles.csv", candles_crossing_new_year())

        with pytest.raises(SystemExit) as error:
            main(
                [
                    "--csv",
                    str(path),
                    "--strategy",
                    "sma-cross",
                    "--by-year",
                    "--split",
                    "0.7",
                ]
            )

        assert error.value.code == 2
        assert "--by-year no se combina con --split" in capsys.readouterr().err
