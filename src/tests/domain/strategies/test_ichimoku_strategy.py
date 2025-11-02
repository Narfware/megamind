from megamind.infrastructure.calculators.pandas_ichimoku_calculator import (
    PandasIchimokuCalculator,
)
from megamind.domain.interfaces.strategy import Operation
from megamind.domain.strategies.ichimoku import IchimokuStrategy
from tests.domain.candles_mother import CandlesMother


class TestIchimokuStrategy:
    def test_returns_buy_operation_when_closes_above_the_cloud(self) -> None:
        candles = CandlesMother.closes_above_cloud()

        calculator = PandasIchimokuCalculator()
        strategy = IchimokuStrategy(calculator=calculator)

        result = strategy.compute(candles)

        assert result.operation == Operation("buy")

    def test_returns_sell_operation_when_closes_under_the_cloud(self) -> None:
        candles = CandlesMother.closes_under_cloud()

        calculator = PandasIchimokuCalculator()
        strategy = IchimokuStrategy(calculator=calculator)

        result = strategy.compute(candles)

        assert result.operation == Operation("sell")
