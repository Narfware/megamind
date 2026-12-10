import pytest

from megamind.domain.candle import Candles
from megamind.domain.indicators.atr import average_true_range
from tests.domain.candles_mother import CandlesMother

# (apertura, máximo, mínimo, cierre). Rangos verdaderos de las velas 1 a 5:
# 2, 3, 3, 4 y 1
HAND_CALCULATED = [
    (9, 10, 8, 9),
    (10, 11, 9, 10),
    (12, 13, 10, 12),
    (10, 12, 9, 10),
    (13, 14, 11, 13),
    (12, 13, 12, 12),
]


class TestAverageTrueRange:
    def test_smooths_the_true_ranges_like_wilder_when_computing_the_atr(self) -> None:
        candles = CandlesMother.from_open_high_low_close(HAND_CALCULATED)

        atr = average_true_range(candles, period=3)

        # Vela 3: (2 + 3 + 3) / 3 = 8/3. Vela 4: (8/3 * 2 + 4) / 3 = 28/9.
        # Vela 5: (28/9 * 2 + 1) / 3 = 65/27
        assert atr == [
            None,
            None,
            None,
            pytest.approx(8 / 3),
            pytest.approx(28 / 9),
            pytest.approx(65 / 27),
        ]

    def test_has_no_value_while_there_are_not_enough_true_ranges(self) -> None:
        candles = CandlesMother.from_open_high_low_close(HAND_CALCULATED[:3])

        atr = average_true_range(candles, period=3)

        # Tres velas dan solo dos rangos verdaderos: aún no hay ATR de periodo 3
        assert atr == [None, None, None]

    def test_keeps_the_value_of_a_candle_when_later_candles_arrive(self) -> None:
        short = CandlesMother.from_open_high_low_close(HAND_CALCULATED[:4])
        long = CandlesMother.from_open_high_low_close(HAND_CALCULATED)

        atr_short = average_true_range(short, period=3)
        atr_long = average_true_range(long, period=3)

        assert atr_long[: len(atr_short)] == atr_short

    def test_uses_the_previous_close_when_the_candle_gaps_up(self) -> None:
        # Cierra en 100 y la siguiente abre en 105: el rango verdadero va desde 100
        candles = CandlesMother.from_open_high_low_close(
            [(100, 101, 99, 100), (105, 106, 104, 105)]
        )

        atr = average_true_range(candles, period=1)

        # max(106 - 104, |106 - 100|, |104 - 100|) = 6
        assert atr == [None, pytest.approx(6)]

    @pytest.mark.parametrize("period", [0, -1])
    def test_rejects_a_period_that_is_not_positive(self, period: int) -> None:
        with pytest.raises(ValueError):
            average_true_range(Candles([]), period=period)
