from datetime import datetime

from megamind.application.backtesting.stops import Exit, FixedStop
from megamind.application.backtesting.trade import ExitReason
from megamind.domain.candle import Candle
from megamind.domain.side import Side
from megamind.domain.stop_rules import stop_rules_for

TIME = datetime(2024, 1, 1)


def candle(open_: float, high: float, low: float, close: float) -> Candle:
    return Candle(
        timestamp=TIME, open=open_, high=high, low=low, close=close, volume=1000
    )


class TestStopAgainstLiquidation:
    def test_the_liquidation_closes_first_when_it_is_tighter_than_the_stop(
        self,
    ) -> None:
        # Un stop de 220 queda por encima de la liquidación (200): salta antes la
        # liquidación, y la salida es a 200
        stop = FixedStop(stop_rules_for(Side.SHORT), level=220)

        exit_ = stop.exit_for(candle(100, 205, 99, 102), liquidation_price=200)

        assert exit_ == Exit(price=200, reason=ExitReason.LIQUIDATION)

    def test_the_stop_closes_first_when_it_is_tighter_than_the_liquidation(
        self,
    ) -> None:
        stop = FixedStop(stop_rules_for(Side.SHORT), level=105)

        exit_ = stop.exit_for(candle(100, 106, 99, 102), liquidation_price=200)

        assert exit_ == Exit(price=105, reason=ExitReason.STOP_LOSS)
