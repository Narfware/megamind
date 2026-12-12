import pytest

from megamind.domain.candle import Candles
from megamind.domain.errors import InsufficientCandles
from megamind.domain.interfaces.strategy import Operation
from megamind.domain.strategies.trend_vote import TrendVoteStrategy
from tests.domain.candles_mother import CandlesMother


class TestTrendVoteStrategy:
    def test_returns_buy_operation_when_every_close_is_above_its_averages(
        self,
    ) -> None:
        result = TrendVoteStrategy(horizons=(2, 3, 5)).compute(
            CandlesMother.sustained_rise(count=10)
        )

        assert result.operation == Operation.BUY

    def test_returns_sell_operation_when_every_close_is_under_its_averages(
        self,
    ) -> None:
        result = TrendVoteStrategy(horizons=(2, 3, 5)).compute(
            CandlesMother.sustained_fall(count=10)
        )

        assert result.operation == Operation.SELL

    def test_returns_buy_operation_when_exactly_half_of_the_votes_are_in_favour(
        self,
    ) -> None:
        # Votos con cierre 110 frente a medias de 2, 4, 6 y 10 velas: 1, 1, 0, 0
        result = TrendVoteStrategy(horizons=(2, 4, 6, 10)).compute(
            _candles_closing_at(_closes_with_two_votes_in_favour())
        )

        assert result.operation == Operation.BUY

    def test_returns_sell_operation_when_only_one_vote_is_in_favour(self) -> None:
        # Mismas velas, horizontes 2, 6, 8 y 10: votos 1, 0, 0, 0
        result = TrendVoteStrategy(horizons=(2, 6, 8, 10)).compute(
            _candles_closing_at(_closes_with_two_votes_in_favour())
        )

        assert result.operation == Operation.SELL

    def test_needs_as_many_candles_as_the_longest_horizon(self) -> None:
        assert TrendVoteStrategy(horizons=(2, 10, 4)).min_candles == 10

    def test_fails_when_there_are_not_enough_candles_for_the_longest_horizon(
        self,
    ) -> None:
        with pytest.raises(InsufficientCandles):
            TrendVoteStrategy(horizons=(2, 4, 6, 10)).compute(
                CandlesMother.sustained_rise(count=9)
            )

    def test_rejects_an_empty_list_of_horizons(self) -> None:
        with pytest.raises(ValueError):
            TrendVoteStrategy(horizons=())

    def test_rejects_a_horizon_that_is_not_positive(self) -> None:
        with pytest.raises(ValueError):
            TrendVoteStrategy(horizons=(10, 0))

    def test_rejects_a_repeated_horizon(self) -> None:
        with pytest.raises(ValueError):
            TrendVoteStrategy(horizons=(10, 20, 10))


def _closes_with_two_votes_in_favour() -> list[float]:
    return [200.0] * 6 + [100.0, 100.0, 100.0, 110.0]


def _candles_closing_at(closes: list[float]) -> Candles:
    return CandlesMother.from_open_close([(close, close) for close in closes])
