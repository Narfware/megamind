from statistics import fmean

from megamind.domain.candle import Candles
from megamind.domain.interfaces.strategy import Operation, Strategy, StrategyResult


class PriceAboveSmaStrategy(Strategy):
    """Compra si el último cierre supera su media simple, vende si queda por debajo."""

    def __init__(self, period: int) -> None:
        if period <= 0:
            raise ValueError("El periodo debe ser positivo")
        self._period = period

    @property
    def min_candles(self) -> int:
        return self._period

    def compute(self, candles: Candles) -> StrategyResult:
        candles.require(self.min_candles)
        average = fmean(candles.closes()[-self._period :])
        price = candles.last().close

        if price > average:
            return StrategyResult(operation=Operation.BUY)

        if price < average:
            return StrategyResult(operation=Operation.SELL)

        return StrategyResult(operation=Operation.HOLD)
