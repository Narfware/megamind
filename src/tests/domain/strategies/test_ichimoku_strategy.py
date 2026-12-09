import pytest

from megamind.domain.errors import InsufficientCandles
from megamind.domain.interfaces.strategy import Operation
from megamind.domain.strategies.ichimoku import IchimokuStrategy
from megamind.infrastructure.calculators.pandas_ichimoku_calculator import (
    PandasIchimokuCalculator,
)
from tests.domain.candles_mother import CandlesMother


class TestIchimokuStrategy:
    def test_returns_buy_operation_when_closes_above_the_cloud(self) -> None:
        result = self._strategy().compute(CandlesMother.closes_above_cloud())

        assert result.operation == Operation.BUY

    def test_returns_sell_operation_when_closes_under_the_cloud(self) -> None:
        result = self._strategy().compute(CandlesMother.closes_under_cloud())

        assert result.operation == Operation.SELL

    def test_returns_hold_operation_when_closes_inside_the_cloud(self) -> None:
        result = self._strategy().compute(CandlesMother.closes_inside_cloud())

        assert result.operation == Operation.HOLD

    def test_needs_the_candles_to_have_a_complete_cloud(self) -> None:
        assert self._strategy().min_candles == 78

    def test_fails_when_there_are_not_enough_candles_for_the_cloud(self) -> None:
        candles = CandlesMother.rising(count=77)

        with pytest.raises(InsufficientCandles):
            self._strategy().compute(candles)

    def test_decides_with_the_minimum_number_of_candles(self) -> None:
        result = self._strategy().compute(CandlesMother.rising(count=78))

        assert result.operation == Operation.BUY

    @staticmethod
    def _strategy() -> IchimokuStrategy:
        return IchimokuStrategy(calculator=PandasIchimokuCalculator())
