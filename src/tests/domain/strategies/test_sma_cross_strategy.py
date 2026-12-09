import pytest

from megamind.domain.errors import InsufficientCandles
from megamind.domain.interfaces.strategy import Operation
from megamind.domain.strategies.sma_cross import SmaCrossStrategy
from tests.domain.candles_mother import CandlesMother


class TestSmaCrossStrategy:
    def test_returns_buy_operation_when_fast_average_is_above_slow_average(
        self,
    ) -> None:
        result = self._strategy().compute(CandlesMother.rising(count=10))

        assert result.operation == Operation.BUY

    def test_returns_sell_operation_when_fast_average_is_under_slow_average(
        self,
    ) -> None:
        result = self._strategy().compute(CandlesMother.falling(count=10))

        assert result.operation == Operation.SELL

    def test_returns_hold_operation_when_both_averages_are_equal(self) -> None:
        result = self._strategy().compute(CandlesMother.flat(count=10))

        assert result.operation == Operation.HOLD

    def test_needs_as_many_candles_as_the_slow_period(self) -> None:
        assert self._strategy().min_candles == 5

    def test_fails_when_there_are_not_enough_candles(self) -> None:
        with pytest.raises(InsufficientCandles):
            self._strategy().compute(CandlesMother.rising(count=4))

    def test_rejects_a_fast_period_that_is_not_shorter_than_the_slow_one(self) -> None:
        with pytest.raises(ValueError):
            SmaCrossStrategy(fast_period=5, slow_period=5)

    @staticmethod
    def _strategy() -> SmaCrossStrategy:
        return SmaCrossStrategy(fast_period=2, slow_period=5)
