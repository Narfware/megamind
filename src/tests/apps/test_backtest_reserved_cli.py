from datetime import datetime, timedelta
from pathlib import Path

import pytest

from megamind.apps.backtest import main
from megamind.domain.candle import Candle, Candles
from tests.apps.write_candles_csv import write_candles_csv

# Diarias desde el 1/10/2026: 61 velas antes del corte (1/12/2026) y 29 reservadas
OCTOBER_START = datetime(2026, 10, 1)


def daily_candles(start: datetime, days: int) -> Candles:
    return Candles(
        Candle(
            timestamp=start + timedelta(days=index),
            open=100 + index,
            high=101 + index,
            low=99 + index,
            close=100 + index,
            volume=1000,
        )
        for index in range(days)
    )


class TestReservedData:
    def test_uses_only_the_candles_before_the_cutoff_and_warns_how_many_it_drops(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(
            tmp_path / "candles.csv", daily_candles(OCTOBER_START, days=90)
        )

        exit_code = main(["--csv", str(path), "--strategy", "rsi", "--split", "0.5"])

        captured = capsys.readouterr()
        # 61 velas utilizables: el 50 % (30) entrena y el resto (31) prueba
        assert exit_code == 0
        assert "Entrenamiento (2026-10-01 → 2026-10-30, 30 velas)" in captured.out
        assert "Prueba (2026-10-31 → 2026-11-30, 31 velas)" in captured.out
        assert "29 velas" in captured.err
        assert "--include-reserved" in captured.err
        assert "Traceback" not in captured.err

    def test_uses_all_the_candles_and_says_so_when_include_reserved_is_given(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(
            tmp_path / "candles.csv", daily_candles(OCTOBER_START, days=90)
        )

        exit_code = main(
            [
                "--csv",
                str(path),
                "--strategy",
                "rsi",
                "--split",
                "0.5",
                "--include-reserved",
            ]
        )

        captured = capsys.readouterr()
        # 90 velas: el 50 % (45) entrena y el resto (45) prueba
        assert exit_code == 0
        assert "Entrenamiento (2026-10-01 → 2026-11-14, 45 velas)" in captured.out
        assert "Prueba (2026-11-15 → 2026-12-29, 45 velas)" in captured.out
        assert (
            "Incluye datos reservados (apertura desde 2026-12-01): 29 velas"
            in captured.out
        )
        assert captured.err == ""

    def test_prints_no_warning_and_no_reserved_line_when_no_candle_is_after_the_cutoff(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(
            tmp_path / "candles.csv", daily_candles(OCTOBER_START, days=61)
        )

        exit_code = main(["--csv", str(path), "--strategy", "rsi", "--split", "0.5"])

        captured = capsys.readouterr()
        assert exit_code == 0
        assert captured.err == ""
        assert "reservad" not in captured.out

    def test_cuts_the_range_given_by_from_and_to_at_the_cutoff(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(
            tmp_path / "candles.csv", daily_candles(OCTOBER_START, days=90)
        )

        exit_code = main(
            [
                "--csv",
                str(path),
                "--strategy",
                "rsi",
                "--split",
                "0.5",
                "--from",
                "2026-10-15",
                "--to",
                "2026-12-10",
            ]
        )

        captured = capsys.readouterr()
        # Del 15/10 al 30/11: 47 velas. El 50 % (23) entrena y el resto (24) prueba
        assert exit_code == 0
        assert "Entrenamiento (2026-10-15 → 2026-11-06, 23 velas)" in captured.out
        assert "Prueba (2026-11-07 → 2026-11-30, 24 velas)" in captured.out
        assert "29 velas" in captured.err

    @pytest.mark.parametrize("start", ["2026-12-01", "2026-12-02"])
    def test_exits_with_usage_error_when_from_is_in_the_reserved_data(
        self,
        tmp_path: Path,
        start: str,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        path = write_candles_csv(
            tmp_path / "candles.csv", daily_candles(OCTOBER_START, days=90)
        )

        with pytest.raises(SystemExit) as error:
            main(["--csv", str(path), "--strategy", "rsi", "--from", start])

        captured = capsys.readouterr()
        assert error.value.code == 2
        assert "--from 2026-12" in captured.err
        assert "--include-reserved" in captured.err
        assert "Traceback" not in captured.err

    def test_accepts_from_in_the_reserved_data_when_include_reserved_is_given(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(
            tmp_path / "candles.csv", daily_candles(OCTOBER_START, days=90)
        )

        exit_code = main(
            [
                "--csv",
                str(path),
                "--strategy",
                "rsi",
                "--from",
                "2026-12-05",
                "--include-reserved",
            ]
        )

        captured = capsys.readouterr()
        # Del 5/12 al 29/12: 25 velas, todas reservadas
        assert exit_code == 0
        assert (
            "Incluye datos reservados (apertura desde 2026-12-01): 25 velas"
            in captured.out
        )
