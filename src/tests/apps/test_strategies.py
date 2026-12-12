from megamind.apps.strategies import STRATEGIES
from megamind.domain.strategies.price_above_sma import PriceAboveSmaStrategy


class TestStrategies:
    def test_offers_sma_100_as_a_price_above_sma_strategy_with_period_100(self) -> None:
        strategy = STRATEGIES["sma-100"]()

        assert isinstance(strategy, PriceAboveSmaStrategy)
        assert strategy.min_candles == 100
