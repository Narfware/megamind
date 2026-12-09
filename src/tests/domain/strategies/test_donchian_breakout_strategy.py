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

    def test_ignores_a_high_older_than_the_entry_window(self) -> None:
        # Entrada 3 (idx 1-3): highs 100, 101, 102 -> máximo 102.
        # El 120 (idx 0) está a 4 velas: fuera. Cierre 110 > 102 -> BUY.
        # Salida 2 (idx 2-3): lows 101, 102 -> mínimo 101. 110 no baja.
        candles = CandlesMother.from_open_close(
            [(120, 120), (100, 100), (101, 101), (102, 102), (110, 110)]
        )

        result = self._strategy().compute(candles)

        assert result.operation == Operation.BUY

    def test_counts_a_high_exactly_entry_window_candles_back(self) -> None:
        # Entrada 3 (idx 1-3): highs 120, 101, 102 -> máximo 120 (a 3 velas).
        # Cierre 110 no supera 120 -> no hay BUY.
        # Salida 2 (idx 2-3): lows 101, 102 -> mínimo 101. 110 no baja -> HOLD.
        candles = CandlesMother.from_open_close(
            [(100, 100), (120, 120), (101, 101), (102, 102), (110, 110)]
        )

        result = self._strategy().compute(candles)

        assert result.operation == Operation.HOLD

    def test_uses_the_entry_window_to_find_the_breakout_high(self) -> None:
        # Mismas velas que el test anterior: el 120 (a 3 velas) cuenta con entrada 3.
        # Con entrada 2 el máximo es 102 y el cierre 110 rompe.
        candles = CandlesMother.from_open_close(
            [(100, 100), (120, 120), (101, 101), (102, 102), (110, 110)]
        )

        with_entry_three = DonchianBreakoutStrategy(entry_window=3, exit_window=2)
        with_entry_two = DonchianBreakoutStrategy(entry_window=2, exit_window=2)

        assert with_entry_three.compute(candles).operation == Operation.HOLD
        assert with_entry_two.compute(candles).operation == Operation.BUY

    def test_ignores_a_low_older_than_the_exit_window(self) -> None:
        # Entrada 3 (idx 1-3): highs 80, 100, 101 -> máximo 101. Cierre 90 no sube.
        # Salida 2 (idx 2-3): lows 100, 101 -> mínimo 100.
        # El 80 (idx 1) está a 3 velas: fuera. Cierre 90 < 100 -> SELL.
        candles = CandlesMother.from_open_close(
            [(100, 100), (80, 80), (100, 100), (101, 101), (90, 90)]
        )

        result = self._strategy().compute(candles)

        assert result.operation == Operation.SELL

    def test_counts_a_low_exactly_exit_window_candles_back(self) -> None:
        # Entrada 3 (idx 1-3): highs 100, 95, 101 -> máximo 101. Cierre 97 no sube.
        # Salida 2 (idx 2-3): lows 95, 101 -> mínimo 95 (a 2 velas).
        # Cierre 97 no baja de 95 -> HOLD.
        candles = CandlesMother.from_open_close(
            [(100, 100), (100, 100), (95, 95), (101, 101), (97, 97)]
        )

        result = self._strategy().compute(candles)

        assert result.operation == Operation.HOLD

    def test_uses_the_exit_window_to_find_the_breakdown_low(self) -> None:
        # Entrada 3 (idx 1-3): highs 90, 100, 101 -> máximo 101. Cierre 95 no sube.
        # Salida 2 (idx 2-3): lows 100, 101 -> mínimo 100. Cierre 95 < 100 -> SELL.
        # Salida 3 (idx 1-3): lows 90, 100, 101 -> mínimo 90. Cierre 95 >= 90 -> HOLD.
        candles = CandlesMother.from_open_close(
            [(100, 100), (90, 90), (100, 100), (101, 101), (95, 95)]
        )

        with_exit_two = DonchianBreakoutStrategy(entry_window=3, exit_window=2)
        with_exit_three = DonchianBreakoutStrategy(entry_window=3, exit_window=3)

        assert with_exit_two.compute(candles).operation == Operation.SELL
        assert with_exit_three.compute(candles).operation == Operation.HOLD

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

    def test_needs_one_more_candle_than_the_exit_window_when_it_is_the_longest(
        self,
    ) -> None:
        assert self._longer_exit_strategy().min_candles == 5

    def test_fails_when_there_are_not_enough_candles_for_a_longer_exit_window(
        self,
    ) -> None:
        with pytest.raises(InsufficientCandles):
            self._longer_exit_strategy().compute(CandlesMother.rising(count=4))

    def test_decides_when_there_are_exactly_min_candles_for_a_longer_exit_window(
        self,
    ) -> None:
        # Entrada 2 (idx 2-3): highs 101, 102 -> máximo 102. Cierre 105 > 102 -> BUY.
        # Salida 4 (idx 0-3): lows 100, 100, 101, 102 -> mínimo 100. 105 no baja.
        candles = CandlesMother.from_open_close(
            [(100, 100), (100, 100), (101, 101), (102, 102), (105, 105)]
        )

        result = self._longer_exit_strategy().compute(candles)

        assert result.operation == Operation.BUY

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

    @staticmethod
    def _longer_exit_strategy() -> DonchianBreakoutStrategy:
        return DonchianBreakoutStrategy(entry_window=2, exit_window=4)
