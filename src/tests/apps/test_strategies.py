import pytest

from megamind.apps.strategies import STRATEGIES
from megamind.domain.strategies.price_above_sma import PriceAboveSmaStrategy


class TestStrategies:
    def test_offers_sma_100_as_a_price_above_sma_strategy_with_period_100(self) -> None:
        strategy = STRATEGIES["sma-100"]()

        assert isinstance(strategy, PriceAboveSmaStrategy)
        assert strategy.min_candles == 100

    @pytest.mark.parametrize(
        ("name", "min_candles"),
        [
            ("trend-vote-fast", 120),
            ("trend-vote", 200),
            ("trend-vote-slow", 300),
        ],
    )
    def test_registers_trend_vote_variant_with_its_longest_horizon(
        self, name: str, min_candles: int
    ) -> None:
        assert STRATEGIES[name]().min_candles == min_candles
