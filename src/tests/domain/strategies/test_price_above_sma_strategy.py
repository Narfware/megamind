import pytest

from megamind.domain.errors import InsufficientCandles
from megamind.domain.interfaces.strategy import Operation
from megamind.domain.strategies.price_above_sma import PriceAboveSmaStrategy
from tests.domain.candles_mother import CandlesMother


class TestPriceAboveSmaStrategy:
    def test_returns_buy_operation_when_last_close_is_above_the_average(
        self,
    ) -> None:
        result = self._strategy().compute(CandlesMother.rising(count=10))

        assert result.operation == Operation.BUY

    def test_returns_sell_operation_when_last_close_is_under_the_average(
        self,
    ) -> None:
        result = self._strategy().compute(CandlesMother.falling(count=10))

        assert result.operation == Operation.SELL

    def test_returns_hold_operation_when_last_close_equals_the_average(self) -> None:
        result = self._strategy().compute(CandlesMother.flat(count=10))

        assert result.operation == Operation.HOLD

    def test_needs_as_many_candles_as_the_period(self) -> None:
        assert self._strategy().min_candles == 5

    def test_fails_when_there_are_not_enough_candles(self) -> None:
        with pytest.raises(InsufficientCandles):
            self._strategy().compute(CandlesMother.rising(count=4))

    @pytest.mark.parametrize("period", [0, -1])
    def test_rejects_a_period_that_is_not_positive(self, period: int) -> None:
        with pytest.raises(ValueError):
            PriceAboveSmaStrategy(period=period)

    @staticmethod
    def _strategy() -> PriceAboveSmaStrategy:
        return PriceAboveSmaStrategy(period=5)
