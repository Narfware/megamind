import pytest

from megamind.domain.errors import InsufficientCandles
from megamind.domain.interfaces.strategy import Operation
from megamind.domain.strategies.rsi import RsiStrategy
from tests.domain.candles_mother import CandlesMother


class TestRsiStrategy:
    def test_returns_buy_operation_when_rsi_falls_under_oversold_level(self) -> None:
        result = self._strategy().compute(CandlesMother.falling(count=15))

        assert result.operation == Operation.BUY

    def test_returns_sell_operation_when_rsi_rises_over_overbought_level(self) -> None:
        result = self._strategy().compute(CandlesMother.rising(count=15))

        assert result.operation == Operation.SELL

    def test_returns_hold_operation_when_rsi_is_between_both_levels(self) -> None:
        result = self._strategy().compute(CandlesMother.sideways(count=15))

        assert result.operation == Operation.HOLD

    def test_returns_hold_operation_when_price_does_not_move(self) -> None:
        result = self._strategy().compute(CandlesMother.flat(count=15))

        assert result.operation == Operation.HOLD

    def test_smooths_gains_and_losses_like_wilder_when_computing_rsi(self) -> None:
        # Cambios +2, -1, -1 con periodo 2: RSI de Wilder = 40, no 0 (media simple
        # de los dos últimos cambios). Por eso 40 queda entre 35 y 45.
        candles = CandlesMother.from_open_close(
            [(100, 100), (100, 102), (102, 101), (101, 100)]
        )
        strategy = RsiStrategy(period=2, oversold=35, overbought=45)

        result = strategy.compute(candles)

        assert result.operation == Operation.HOLD

    def test_needs_one_more_candle_than_the_period(self) -> None:
        assert self._strategy().min_candles == 15

    def test_fails_when_there_are_not_enough_candles(self) -> None:
        with pytest.raises(InsufficientCandles):
            self._strategy().compute(CandlesMother.falling(count=14))

    def test_decides_when_there_are_exactly_the_minimum_candles(self) -> None:
        result = self._strategy().compute(CandlesMother.rising(count=15))

        assert result.operation == Operation.SELL

    @pytest.mark.parametrize(
        ("period", "oversold", "overbought"),
        [
            (0, 30, 70),
            (-1, 30, 70),
            (14, 70, 30),
            (14, 50, 50),
            (14, 0, 70),
            (14, 30, 100),
        ],
    )
    def test_rejects_invalid_parameters(
        self, period: int, oversold: float, overbought: float
    ) -> None:
        with pytest.raises(ValueError):
            RsiStrategy(period=period, oversold=oversold, overbought=overbought)

    @staticmethod
    def _strategy() -> RsiStrategy:
        return RsiStrategy(period=14, oversold=30, overbought=70)
