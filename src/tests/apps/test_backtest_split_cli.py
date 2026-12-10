from pathlib import Path

import pytest

from megamind.apps.backtest import main
from tests.apps.write_candles_csv import write_candles_csv
from tests.domain.candles_mother import START, STEP, CandlesMother


class TestBacktestSplit:
    def test_reports_the_train_and_test_blocks_for_each_strategy(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(
            tmp_path / "candles.csv", CandlesMother.rising(count=120)
        )

        exit_code = main(
            ["--csv", str(path), "--strategy", "sma-cross", "rsi", "--split", "0.7"]
        )

        output = capsys.readouterr().out
        assert exit_code == 0
        assert output.count("Entrenamiento (") == 2
        assert output.count("Prueba (") == 2
        # 84 de 120 velas para entrenar y 36 para probar
        assert "Entrenamiento (2024-01-01 → 2024-01-04, 84 velas)" in output
        assert "Prueba (2024-01-04 → 2024-01-05, 36 velas)" in output

    def test_shows_the_buy_and_hold_max_drawdown_of_each_block_on_its_own(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(tmp_path / "candles.csv", CandlesMother.two_swings())

        exit_code = main(
            ["--csv", str(path), "--strategy", "rsi", "--fee", "0", "--split", "0.5"]
        )

        train, test = capsys.readouterr().out.split("Prueba (")
        assert exit_code == 0
        # Entrenamiento (velas 0 a 19): 10000 -> 12000 -> 8000. (12000 - 8000) / 12000
        assert "Máxima caída (comprar y mantener): 33.33%" in train
        # Prueba (velas 20 a 39): 100 unidades desde la vela 35. 11000 -> 7700 (cierre
        # 77). (11000 - 7700) / 11000
        assert "Máxima caída (comprar y mantener): 30.00%" in test

    @pytest.mark.parametrize(
        ("split", "message"),
        [
            # 20 velas de entrenamiento; sma-cross necesita 31
            (
                "0.5",
                "El tramo de entrenamiento tiene 20 velas y necesita al menos 31",
            ),
            # 4 velas de prueba; sma-cross necesita 31
            ("0.9", "El tramo de prueba tiene 4 velas y necesita al menos 31"),
        ],
    )
    def test_names_the_segment_that_is_too_short_and_exits_with_one(
        self,
        tmp_path: Path,
        split: str,
        message: str,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        path = write_candles_csv(tmp_path / "candles.csv", CandlesMother.rising(40))

        exit_code = main(
            ["--csv", str(path), "--strategy", "sma-cross", "--split", split]
        )

        captured = capsys.readouterr()
        assert exit_code == 1
        assert message in captured.err
        assert "Traceback" not in captured.err
        assert captured.out == ""

    def test_exits_with_one_when_the_split_leaves_a_segment_empty(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(tmp_path / "candles.csv", CandlesMother.rising(40))

        exit_code = main(["--csv", str(path), "--split", "0.01"])

        captured = capsys.readouterr()
        assert exit_code == 1
        assert "quedaría vacío" in captured.err
        assert "Traceback" not in captured.err

    @pytest.mark.parametrize("split", ["0", "1", "1.5", "-0.2", "abc"])
    def test_exits_with_usage_error_when_the_split_is_outside_zero_and_one(
        self, tmp_path: Path, split: str, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as error:
            main(["--csv", str(tmp_path / "missing.csv"), "--split", split])

        assert error.value.code == 2
        assert "Traceback" not in capsys.readouterr().err


class TestBacktestRange:
    @pytest.mark.parametrize(
        ("start", "end"),
        [
            ("2024-01-03T12:00:00", "2024-01-05T04:00:00"),
            ("2024-01-03T12:00:00Z", "2024-01-05T04:00:00Z"),
        ],
    )
    def test_keeps_the_candles_from_start_up_to_end_before_splitting(
        self,
        tmp_path: Path,
        start: str,
        end: str,
        capsys: pytest.CaptureFixture[str],
    ) -> None:
        path = write_candles_csv(
            tmp_path / "candles.csv", CandlesMother.rising(count=120)
        )

        # Velas 60 a 99: 40 velas, que se parten en 20 y 20
        exit_code = main(
            [
                "--csv",
                str(path),
                "--strategy",
                "rsi",
                "--split",
                "0.5",
                "--from",
                start,
                "--to",
                end,
            ]
        )

        output = capsys.readouterr().out
        assert exit_code == 0
        assert "Entrenamiento (2024-01-03 → 2024-01-04, 20 velas)" in output
        assert "Prueba (2024-01-04 → 2024-01-05, 20 velas)" in output

    @pytest.mark.parametrize(
        ("start", "end"),
        [
            ("2024-01-05", "2024-01-05"),
            ("2024-01-06", "2024-01-05"),
        ],
    )
    def test_exits_with_usage_error_when_from_is_not_before_to(
        self, tmp_path: Path, start: str, end: str, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as error:
            main(
                [
                    "--csv",
                    str(tmp_path / "missing.csv"),
                    "--from",
                    start,
                    "--to",
                    end,
                ]
            )

        assert error.value.code == 2
        assert "Traceback" not in capsys.readouterr().err

    def test_exits_with_usage_error_when_a_date_is_not_in_utc(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as error:
            main(
                [
                    "--csv",
                    str(tmp_path / "missing.csv"),
                    "--from",
                    (START + STEP).isoformat() + "+02:00",
                    "--to",
                    "2024-01-05",
                ]
            )

        assert error.value.code == 2
        assert "no está en UTC" in capsys.readouterr().err
