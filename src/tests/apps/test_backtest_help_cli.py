import pytest

from megamind.apps.backtest import main


class TestHelp:
    def test_prints_the_help_and_exits_with_zero_when_asked(
        self, capsys: pytest.CaptureFixture[str]
    ) -> None:
        with pytest.raises(SystemExit) as error:
            main(["--help"])

        output = " ".join(capsys.readouterr().out.split())
        assert error.value.code == 0
        assert "--stop-loss" in output
        assert "Cierre si cae este % desde la compra (0.05)" in output
