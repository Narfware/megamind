import pytest

from megamind.domain.indicators.true_range import true_range
from tests.domain.candles_mother import CandlesMother


class TestTrueRange:
    def test_is_high_minus_low_when_the_previous_close_is_inside_the_candle(
        self,
    ) -> None:
        # Cierre anterior 9. Vela: max - min = 4; |12 - 9| = 3; |8 - 9| = 1
        candles = CandlesMother.from_open_high_low_close(
            [(9, 10, 8, 9), (9, 12, 8, 11)]
        )

        result = true_range(candles[0], candles[1])

        assert result == pytest.approx(4)

    def test_uses_the_previous_close_when_the_candle_gaps_up(self) -> None:
        # Cierre anterior 100; la vela abre en 105. max - min = 2;
        # |106 - 100| = 6; |104 - 100| = 4
        candles = CandlesMother.from_open_high_low_close(
            [(100, 101, 99, 100), (105, 106, 104, 105)]
        )

        result = true_range(candles[0], candles[1])

        assert result == pytest.approx(6)

    def test_uses_the_previous_close_when_the_candle_gaps_down(self) -> None:
        # Cierre anterior 100; la vela abre en 95. max - min = 2;
        # |96 - 100| = 4; |94 - 100| = 6
        candles = CandlesMother.from_open_high_low_close(
            [(100, 101, 99, 100), (95, 96, 94, 95)]
        )

        result = true_range(candles[0], candles[1])

        assert result == pytest.approx(6)
