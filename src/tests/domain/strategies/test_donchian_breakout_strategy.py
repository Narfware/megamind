import pytest

from megamind.domain.errors import InsufficientCandles
from megamind.domain.interfaces.strategy import Operation
from megamind.domain.strategies.donchian_breakout import DonchianBreakoutStrategy
from tests.domain.candles_mother import CandlesMother

# Ventanas de la estrategia de los tests: entrada de 3 velas, salida de 2
ENTRY_WINDOW = 3
EXIT_WINDOW = 2


class TestDonchianBreakoutStrategy:
    def test_returns_buy_operation_when_close_breaks_above_the_entry_channel(
        self,
    ) -> None:
        candles = CandlesMother.from_open_close(
            [(99, 100), (100, 101), (101, 102), (102, 103), (103, 106)]
        )

        result = self._strategy().compute(candles)

        assert result.operation == Operation.BUY

    def test_returns_sell_operation_when_close_breaks_below_the_exit_channel(
        self,
    ) -> None:
        candles = CandlesMother.from_open_close(
            [(100, 101), (101, 102), (102, 103), (101, 98)]
        )

        result = self._strategy().compute(candles)

        assert result.operation == Operation.SELL

    def test_returns_hold_operation_when_close_stays_inside_the_channels(self) -> None:
        candles = CandlesMother.from_open_close(
            [(100, 101), (101, 102), (102, 103), (102, 102.5)]
        )

        result = self._strategy().compute(candles)

        assert result.operation == Operation.HOLD

    def test_ignores_a_high_above_the_entry_channel_when_close_stays_inside(
        self,
    ) -> None:
        candles = CandlesMother.from_open_close(
            [(100, 101), (101, 102), (102, 103), (110, 102.5)]
        )

        result = self._strategy().compute(candles)

        assert result.operation == Operation.HOLD

    def test_ignores_a_low_below_the_exit_channel_when_close_stays_inside(
        self,
    ) -> None:
        candles = CandlesMother.from_open_close(
            [(100, 101), (101, 102), (102, 103), (99, 102.5)]
        )

        result = self._strategy().compute(candles)

        assert result.operation == Operation.HOLD

    def test_needs_one_more_candle_than_the_longest_window(self) -> None:
        assert self._strategy().min_candles == 4

    def test_decides_when_there_are_exactly_min_candles(self) -> None:
        candles = CandlesMother.from_open_close(
            [(100, 101), (101, 102), (102, 103), (103, 106)]
        )

        result = self._strategy().compute(candles)

        assert result.operation == Operation.BUY

    def test_fails_when_there_are_not_enough_candles(self) -> None:
        with pytest.raises(InsufficientCandles):
            self._strategy().compute(CandlesMother.rising(count=3))

    def test_rejects_an_entry_window_that_is_not_positive(self) -> None:
        with pytest.raises(ValueError):
            DonchianBreakoutStrategy(entry_window=0, exit_window=EXIT_WINDOW)

    def test_rejects_an_exit_window_that_is_not_positive(self) -> None:
        with pytest.raises(ValueError):
            DonchianBreakoutStrategy(entry_window=ENTRY_WINDOW, exit_window=0)

    @staticmethod
    def _strategy() -> DonchianBreakoutStrategy:
        return DonchianBreakoutStrategy(
            entry_window=ENTRY_WINDOW, exit_window=EXIT_WINDOW
        )
