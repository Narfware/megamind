import pytest

from megamind.domain.candle import Candles
from megamind.domain.errors import InsufficientCandles
from megamind.domain.indicators.adx import average_directional_index
from megamind.domain.interfaces.strategy import Operation, Strategy, StrategyResult
from megamind.domain.strategies.regime_filtered import RegimeFilteredStrategy
from tests.domain.candles_mother import CandlesMother

ADX_PERIOD = 14
MIN_ADX = 25


class FixedSignalStrategy(Strategy):
    """Emite siempre la misma señal, sin mirar las velas."""

    def __init__(self, operation: Operation, min_candles: int) -> None:
        self._operation = operation
        self._min_candles = min_candles

    @property
    def min_candles(self) -> int:
        return self._min_candles

    def compute(self, candles: Candles) -> StrategyResult:
        return StrategyResult(operation=self._operation)


class TestRegimeFilteredStrategy:
    def test_turns_buy_into_hold_when_adx_is_under_the_threshold(self) -> None:
        strategy = self._filtered(Operation.BUY)

        result = strategy.compute(CandlesMother.flat(count=30))

        assert result.operation == Operation.HOLD

    def test_keeps_buy_when_adx_is_over_the_threshold(self) -> None:
        strategy = self._filtered(Operation.BUY)

        result = strategy.compute(CandlesMother.rising(count=30))

        assert result.operation == Operation.BUY

    def test_keeps_buy_when_adx_equals_the_threshold(self) -> None:
        candles = CandlesMother.sideways(count=30)
        threshold = average_directional_index(candles, ADX_PERIOD)
        strategy = RegimeFilteredStrategy(
            FixedSignalStrategy(Operation.BUY, min_candles=1),
            adx_period=ADX_PERIOD,
            min_adx=threshold,
        )

        result = strategy.compute(candles)

        assert result.operation == Operation.BUY

    @pytest.mark.parametrize("operation", [Operation.SELL, Operation.HOLD])
    def test_never_filters_sell_or_hold_even_when_adx_is_under_the_threshold(
        self, operation: Operation
    ) -> None:
        strategy = self._filtered(operation)

        result = strategy.compute(CandlesMother.flat(count=30))

        assert result.operation == operation

    @pytest.mark.parametrize(
        ("strategy_min_candles", "expected"),
        [
            (3, 2 * ADX_PERIOD),
            (40, 40),
        ],
    )
    def test_needs_the_larger_of_the_strategy_and_adx_minimums(
        self, strategy_min_candles: int, expected: int
    ) -> None:
        strategy = RegimeFilteredStrategy(
            FixedSignalStrategy(Operation.BUY, min_candles=strategy_min_candles),
            adx_period=ADX_PERIOD,
            min_adx=MIN_ADX,
        )

        assert strategy.min_candles == expected

    def test_fails_when_there_are_not_enough_candles(self) -> None:
        strategy = self._filtered(Operation.BUY)

        with pytest.raises(InsufficientCandles):
            strategy.compute(CandlesMother.rising(count=2 * ADX_PERIOD - 1))

    @pytest.mark.parametrize(
        ("adx_period", "min_adx"),
        [
            (0, MIN_ADX),
            (-1, MIN_ADX),
            (ADX_PERIOD, 0),
            (ADX_PERIOD, -1),
        ],
    )
    def test_rejects_invalid_parameters(self, adx_period: int, min_adx: float) -> None:
        with pytest.raises(ValueError):
            RegimeFilteredStrategy(
                FixedSignalStrategy(Operation.BUY, min_candles=1),
                adx_period=adx_period,
                min_adx=min_adx,
            )

    @staticmethod
    def _filtered(operation: Operation) -> RegimeFilteredStrategy:
        return RegimeFilteredStrategy(
            FixedSignalStrategy(operation, min_candles=1),
            adx_period=ADX_PERIOD,
            min_adx=MIN_ADX,
        )
