import re
from pathlib import Path

import pytest

from megamind.apps.backtest import main
from tests.apps.write_candles_csv import write_candles_csv
from tests.domain.candles_mother import CandlesMother

OPERATIONS_WITH_SIDES = re.compile(r"Operaciones: +\d+ \(\d+ largas, \d+ cortas\)")


@pytest.fixture
def falling_csv(tmp_path: Path) -> Path:
    return write_candles_csv(tmp_path / "candles.csv", CandlesMother.falling(count=120))


class TestShortOption:
    def test_reports_the_long_and_short_trades_when_short_is_on(
        self, falling_csv: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        exit_code = main(
            ["--csv", str(falling_csv), "--strategy", "sma-cross", "--short"]
        )

        output = capsys.readouterr().out
        assert exit_code == 0
        assert OPERATIONS_WITH_SIDES.search(output)

    def test_keeps_the_operations_line_as_before_without_short(
        self, falling_csv: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        exit_code = main(["--csv", str(falling_csv), "--strategy", "sma-cross"])

        output = capsys.readouterr().out
        assert exit_code == 0
        assert re.search(r"Operaciones: +\d+\n", output)

    def test_accepts_a_funding_rate_with_short(
        self, falling_csv: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        exit_code = main(
            [
                "--csv",
                str(falling_csv),
                "--strategy",
                "sma-cross",
                "--short",
                "--funding-rate",
                "0.0001",
            ]
        )

        assert exit_code == 0
        assert "== sma-cross ==" in capsys.readouterr().out

    def test_exits_with_usage_error_when_funding_rate_has_no_short(
        self, falling_csv: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as error:
            main(["--csv", str(falling_csv), "--funding-rate", "0.0001"])

        assert error.value.code == 2
        assert "--funding-rate requiere --short" in capsys.readouterr().err

    def test_exits_with_usage_error_when_funding_rate_is_negative(
        self, falling_csv: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as error:
            main(
                [
                    "--csv",
                    str(falling_csv),
                    "--short",
                    "--funding-rate",
                    "-0.0001",
                ]
            )

        assert error.value.code == 2
        err = capsys.readouterr().err
        assert "negativa" in err
        assert "Traceback" not in err


class TestShortWithOtherOptions:
    def test_combines_with_split(
        self, falling_csv: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        exit_code = main(
            [
                "--csv",
                str(falling_csv),
                "--strategy",
                "sma-cross",
                "--short",
                "--split",
                "0.7",
            ]
        )

        output = capsys.readouterr().out
        assert exit_code == 0
        assert "Entrenamiento (" in output
        assert "Prueba (" in output
        assert OPERATIONS_WITH_SIDES.search(output)

    def test_combines_with_by_year(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(
            tmp_path / "candles.csv", CandlesMother.falling(count=120)
        )

        exit_code = main(
            ["--csv", str(path), "--strategy", "sma-cross", "--short", "--by-year"]
        )

        output = capsys.readouterr().out
        assert exit_code == 0
        assert "Por año (UTC, una sola ejecución)" in output
        assert OPERATIONS_WITH_SIDES.search(output)

    def test_combines_with_the_adx_filter(
        self, falling_csv: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        exit_code = main(
            [
                "--csv",
                str(falling_csv),
                "--strategy",
                "sma-cross",
                "--short",
                "--adx-min",
                "20",
            ]
        )

        output = capsys.readouterr().out
        assert exit_code == 0
        assert "== sma-cross + adx>=20 ==" in output
        assert OPERATIONS_WITH_SIDES.search(output)
