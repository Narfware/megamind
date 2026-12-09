from pathlib import Path

import pytest

from megamind.apps.backtest import main
from megamind.apps.strategies import STRATEGIES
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
