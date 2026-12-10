from datetime import datetime

from tests.domain.candles_mother import START, STEP, CandlesMother


def hour(index: int) -> datetime:
    return START + STEP * index


class TestCandles:
    def test_between_keeps_the_start_and_drops_the_end(self) -> None:
        candles = CandlesMother.rising(count=5)

        result = candles.between(start=hour(1), end=hour(3))

        assert result.timestamps() == [hour(1), hour(2)]

    def test_between_without_limits_keeps_every_candle(self) -> None:
        candles = CandlesMother.rising(count=3)

        result = candles.between(start=None, end=None)

        assert result.timestamps() == [hour(0), hour(1), hour(2)]

    def test_between_with_only_a_start_keeps_everything_from_it_on(self) -> None:
        candles = CandlesMother.rising(count=4)

        result = candles.between(start=hour(2), end=None)

        assert result.timestamps() == [hour(2), hour(3)]

    def test_split_puts_the_first_candles_in_train_and_the_rest_in_test(self) -> None:
        candles = CandlesMother.rising(count=10)

        train, test = candles.split(0.7)

        assert train.timestamps() == [hour(index) for index in range(7)]
        assert test.timestamps() == [hour(7), hour(8), hour(9)]
