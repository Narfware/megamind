from pathlib import Path

import pytest

from megamind.apps.backtest import main
from megamind.apps.strategies import STRATEGIES
from tests.apps.write_candles_csv import write_candles_csv
from tests.domain.candles_mother import CandlesMother


def test_offers_rsi_as_a_strategy_name() -> None:
    assert "rsi" in STRATEGIES


def test_prints_a_report_for_each_chosen_strategy(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "candles.csv"
    rows = ["timestamp,open,high,low,close,volume"]
    rows += [
        f"{c.timestamp.isoformat()},{c.open},{c.high},{c.low},{c.close},{c.volume}"
        for c in CandlesMother.rising(count=120)
    ]
    path.write_text("\n".join(rows))

    exit_code = main(["--csv", str(path), "--strategy", "sma-cross", "ichimoku"])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert "== sma-cross ==" in output
    assert "== ichimoku ==" in output
    assert "Rentabilidad:" in output


def test_shows_the_buy_and_hold_max_drawdown_next_to_the_strategys(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_candles_csv(tmp_path / "candles.csv", CandlesMother.two_swings())

    exit_code = main(["--csv", str(path), "--strategy", "rsi", "--fee", "0"])

    output = capsys.readouterr().out
    # Benchmark: 100 unidades desde la vela 15. Equity 10000 -> 12000 (cierre 120)
    # -> 7700 (cierre 77, vela 38) y 9500 al final. Caída: (12000 - 7700) / 12000
    assert exit_code == 0
    assert "Máxima caída:       " in output
    assert "Máxima caída (comprar y mantener): 35.83%" in output


def test_limits_the_buy_and_hold_max_drawdown_to_the_chosen_range(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = write_candles_csv(tmp_path / "candles.csv", CandlesMother.two_swings())

    exit_code = main(
        [
            "--csv",
            str(path),
            "--strategy",
            "rsi",
            "--fee",
            "0",
            "--to",
            "2024-01-01T20:00:00Z",
        ]
    )

    # Solo velas 0 a 19: equity 10000 -> 12000 -> 8000 (cierre 80)
    # Caída: (12000 - 8000) / 12000
    assert exit_code == 0
    assert "Máxima caída (comprar y mantener): 33.33%" in capsys.readouterr().out


def test_shows_sharpe_and_trade_averages_as_unavailable_without_trades(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    flat = CandlesMother.from_open_close([(100, 100)] * 120)
    path = write_candles_csv(tmp_path / "candles.csv", flat)

    exit_code = main(["--csv", str(path), "--strategy", "sma-cross", "--fee", "0"])

    # Precio plano (apertura = cierre): ninguna variación de equity, así que Sharpe 0
    output = capsys.readouterr().out
    assert exit_code == 0
    assert "Operaciones:        0" in output
    assert "Sharpe:             0.00 (error estándar" in output
    assert "Sharpe (comprar y mantener): 0.00 (error estándar" in output
    assert "Media por operación: no disponible" in output
    assert "Coste medio por operación: no disponible" in output


def test_accepts_the_stop_loss_and_position_size_options(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    path = tmp_path / "candles.csv"
    rows = ["timestamp,open,high,low,close,volume"]
    rows += [
        f"{c.timestamp.isoformat()},{c.open},{c.high},{c.low},{c.close},{c.volume}"
        for c in CandlesMother.rising(count=120)
    ]
    path.write_text("\n".join(rows))

    exit_code = main(
        [
            "--csv",
            str(path),
            "--strategy",
            "sma-cross",
            "--stop-loss",
            "0.05",
            "--position-size",
            "0.5",
        ]
    )

    assert exit_code == 0
    assert "== sma-cross ==" in capsys.readouterr().out


@pytest.mark.parametrize(
    "options",
    [
        ["--stop-loss", "5"],
        ["--stop-loss", "0"],
        ["--position-size", "0"],
        ["--position-size", "1.5"],
    ],
)
def test_exits_with_usage_error_when_an_option_is_out_of_range(
    tmp_path: Path, options: list[str], capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit) as error:
        main(["--csv", str(tmp_path / "missing.csv"), *options])

    assert error.value.code == 2
    assert "Traceback" not in capsys.readouterr().err


class TestTrailingAtrOption:
    def test_accepts_the_trailing_atr_and_atr_period_options(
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
                "--trailing-atr",
                "3",
                "--atr-period",
                "10",
            ]
        )

        assert exit_code == 0
        assert "== sma-cross ==" in capsys.readouterr().out

    def test_exits_with_usage_error_when_atr_period_has_no_trailing_atr(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as error:
            main(
                [
                    "--csv",
                    str(tmp_path / "missing.csv"),
                    "--atr-period",
                    "10",
                ]
            )

        assert error.value.code == 2
        assert "--atr-period requiere --trailing-atr" in capsys.readouterr().err

    def test_exits_with_usage_error_when_it_is_combined_with_stop_loss(
        self, tmp_path: Path, capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(
            tmp_path / "candles.csv", CandlesMother.rising(count=120)
        )

        with pytest.raises(SystemExit) as error:
            main(
                [
                    "--csv",
                    str(path),
                    "--strategy",
                    "sma-cross",
                    "--trailing-atr",
                    "3",
                    "--stop-loss",
                    "0.05",
                ]
            )

        assert error.value.code == 2
        assert "excluyentes" in capsys.readouterr().err

    @pytest.mark.parametrize(
        "options",
        [
            ["--trailing-atr", "0"],
            ["--trailing-atr", "-1"],
            ["--trailing-atr", "3", "--atr-period", "0"],
        ],
    )
    def test_exits_with_usage_error_when_a_trailing_atr_value_is_not_positive(
        self, tmp_path: Path, options: list[str], capsys: pytest.CaptureFixture[str]
    ) -> None:
        path = write_candles_csv(
            tmp_path / "candles.csv", CandlesMother.rising(count=120)
        )

        with pytest.raises(SystemExit) as error:
            main(["--csv", str(path), *options])

        assert error.value.code == 2
        assert "Traceback" not in capsys.readouterr().err
