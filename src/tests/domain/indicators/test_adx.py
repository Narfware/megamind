import pytest

from megamind.domain.errors import InsufficientCandles
from megamind.domain.indicators.adx import (
    average_directional_index,
    minimum_candles,
)
from tests.domain.candles_mother import CandlesMother


class TestAverageDirectionalIndex:
    def test_matches_the_value_calculated_by_hand_with_period_two(self) -> None:
        # Velas (apertura, máximo, mínimo, cierre). Con periodo 2 hacen falta 4.
        #
        # Movimientos entre velas consecutivas (up = máximo - máximo anterior,
        # down = mínimo anterior - mínimo; solo cuenta el mayor y si es positivo):
        #   vela 1: up 3, down -1 -> +DM 3, -DM 0; TR = max(4, 4, 0) = 4
        #   vela 2: up 0, down 1  -> +DM 0, -DM 1; TR = max(5, 1, 4) = 5
        #   vela 3: up 0, down 2  -> +DM 0, -DM 2; TR = max(7, 4, 3) = 7
        candles = CandlesMother.from_open_high_low_close(
            [
                (9, 10, 8, 9),
                (12, 13, 9, 12),
                (9, 13, 8, 9),
                (7, 13, 6, 7),
            ]
        )

        # Primer suavizado: suma de las velas 1 y 2 -> TR 9, +DM 3, -DM 1
        #   +DI = 100 * 3 / 9 = 33,3    -DI = 100 * 1 / 9 = 11,1
        #   DX2 = 100 * |33,3 - 11,1| / (33,3 + 11,1) = 50
        #
        # Segundo suavizado con la vela 3: TR = 9 - 9/2 + 7 = 11,5
        #   +DM = 3 - 3/2 + 0 = 1,5    -DM = 1 - 1/2 + 2 = 2,5
        #   DX3 = 100 * |1,5 - 2,5| / (1,5 + 2,5) = 25
        #
        # ADX = media de los DX del periodo = (50 + 25) / 2 = 37,5
        result = average_directional_index(candles, period=2)

        assert result == pytest.approx(37.5)

    def test_is_high_when_price_rises_steadily(self) -> None:
        result = average_directional_index(CandlesMother.rising(count=30), period=14)

        assert result == pytest.approx(100)

    def test_is_low_when_price_moves_sideways(self) -> None:
        result = average_directional_index(CandlesMother.sideways(count=30), period=14)

        assert result < 25

    def test_is_zero_when_price_does_not_move(self) -> None:
        result = average_directional_index(CandlesMother.flat(count=30), period=14)

        assert result == 0

    def test_does_not_change_when_the_candles_after_the_last_one_are_different(
        self,
    ) -> None:
        prefix = [
            (100.0, 102.0),
            (102.0, 101.0),
            (101.0, 104.0),
            (104.0, 103.0),
            (103.0, 106.0),
        ]
        with_rising_future = CandlesMother.from_open_close(prefix + [(106.0, 120.0)])
        with_falling_future = CandlesMother.from_open_close(prefix + [(106.0, 80.0)])

        result_with_rising = average_directional_index(
            with_rising_future.up_to(4), period=2
        )
        result_with_falling = average_directional_index(
            with_falling_future.up_to(4), period=2
        )

        assert result_with_rising == result_with_falling

    @pytest.mark.parametrize("period", [0, -1])
    def test_rejects_a_period_that_is_not_positive(self, period: int) -> None:
        with pytest.raises(ValueError):
            average_directional_index(CandlesMother.rising(count=30), period=period)


class TestMinimumCandlesForAdx:
    @pytest.mark.parametrize(("period", "expected"), [(2, 4), (3, 6), (14, 28)])
    def test_needs_twice_the_period(self, period: int, expected: int) -> None:
        assert minimum_candles(period) == expected

    @pytest.mark.parametrize(("period", "candles"), [(2, 3), (3, 5)])
    def test_fails_when_there_is_one_candle_less_than_the_minimum(
        self, period: int, candles: int
    ) -> None:
        with pytest.raises(InsufficientCandles):
            average_directional_index(CandlesMother.rising(count=candles), period)
