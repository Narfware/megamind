import pytest

from megamind.application.backtesting.backtest_config import BacktestConfig


def config_with(funding_rate: float) -> BacktestConfig:
    return BacktestConfig(
        initial_cash=1000,
        fee_rate=0,
        stop_loss_rate=None,
        position_fraction=1,
        trailing_atr=None,
        allow_short=True,
        funding_rate=funding_rate,
    )


class TestBacktestConfigFunding:
    def test_accepts_a_zero_funding_rate(self) -> None:
        assert config_with(funding_rate=0).funding_rate == 0

    def test_rejects_a_negative_funding_rate(self) -> None:
        with pytest.raises(ValueError):
            config_with(funding_rate=-0.0001)
