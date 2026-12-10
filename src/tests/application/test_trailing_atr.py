import pytest

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.trailing_atr import TrailingAtr


class TestTrailingAtr:
    @pytest.mark.parametrize(
        ("multiplier", "period"),
        [(0, 14), (-1, 14), (3, 0), (3, -2)],
    )
    def test_rejects_a_multiplier_or_a_period_that_is_not_positive(
        self, multiplier: float, period: int
    ) -> None:
        with pytest.raises(ValueError):
            TrailingAtr(multiplier=multiplier, period=period)


class TestBacktestConfig:
    def test_accepts_a_trailing_atr_without_a_stop_loss(self) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0,
            stop_loss_rate=None,
            position_fraction=1,
            trailing_atr=TrailingAtr(multiplier=3, period=14),
            allow_short=False,
            funding_rate=0.0,
        )

        assert config.trailing_atr == TrailingAtr(multiplier=3, period=14)

    def test_rejects_a_stop_loss_together_with_a_trailing_atr(self) -> None:
        with pytest.raises(ValueError):
            BacktestConfig(
                initial_cash=1000,
                fee_rate=0,
                stop_loss_rate=0.05,
                position_fraction=1,
                trailing_atr=TrailingAtr(multiplier=3, period=14),
                allow_short=False,
                funding_rate=0.0,
            )
