from pathlib import Path

import pytest

from megamind.apps.backtest import main
from tests.apps.write_candles_csv import write_candles_csv
from tests.domain.candles_mother import CandlesMother


class TestBacktestAdxFilter:
    def test_names_the_strategy_with_the_filter_in_the_report(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(
            tmp_path / "candles.csv", CandlesMother.rising(count=120)
        )

        exit_code = main(
            ["--csv", str(path), "--strategy", "sma-cross", "--adx-min", "25"]
        )

        output = capsys.readouterr().out
        assert exit_code == 0
        assert "== sma-cross + adx>=25 ==" in output
        assert "== sma-cross ==" not in output

    def test_applies_the_filter_to_each_strategy_in_split_mode(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(
            tmp_path / "candles.csv", CandlesMother.rising(count=120)
        )

        exit_code = main(
            [
                "--csv",
                str(path),
                "--strategy",
                "sma-cross",
                "rsi",
                "--adx-min",
                "25",
                "--split",
                "0.7",
            ]
        )

        output = capsys.readouterr().out
        assert exit_code == 0
        assert "== sma-cross + adx>=25 ==" in output
        assert "== rsi + adx>=25 ==" in output
        assert output.count("Prueba (") == 2

    def test_applies_the_filter_with_a_custom_period(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(
            tmp_path / "candles.csv", CandlesMother.rising(count=120)
        )

        exit_code = main(
            [
                "--csv",
                str(path),
                "--strategy",
                "sma-cross",
                "--adx-min",
                "25",
                "--adx-period",
                "10",
            ]
        )

        assert exit_code == 0
        assert "== sma-cross + adx>=25 ==" in capsys.readouterr().out

    def test_exits_with_usage_error_when_adx_period_has_no_adx_min(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as error:
            main(
                [
                    "--csv",
                    str(tmp_path / "missing.csv"),
                    "--adx-period",
                    "10",
                ]
            )

        assert error.value.code == 2
        assert "--adx-period requiere --adx-min" in capsys.readouterr().err

    @pytest.mark.parametrize(
        "options",
        [
            ["--adx-min", "0"],
            ["--adx-min", "-5"],
            ["--adx-period", "0"],
            ["--adx-period", "-1"],
        ],
    )
    def test_exits_with_usage_error_when_a_value_is_not_positive(
        self, tmp_path: Path, options: list[str], capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as error:
            main(["--csv", str(tmp_path / "missing.csv"), *options])

        assert error.value.code == 2
        assert "Traceback" not in capsys.readouterr().err
