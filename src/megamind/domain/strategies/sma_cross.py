from statistics import fmean

from megamind.domain.candle import Candles
from megamind.domain.interfaces.strategy import Operation, Strategy, StrategyResult


class SmaCrossStrategy(Strategy):
    """Compra mientras la media rápida está por encima de la lenta, vende por debajo."""

    def __init__(self, fast_period: int, slow_period: int) -> None:
        if not 0 < fast_period < slow_period:
            raise ValueError("El periodo rápido debe ser positivo y menor que el lento")
        self._fast_period = fast_period
        self._slow_period = slow_period

    @property
    def min_candles(self) -> int:
        return self._slow_period

    def compute(self, candles: Candles) -> StrategyResult:
        candles.require(self.min_candles)
        closes = candles.closes()
        fast = fmean(closes[-self._fast_period :])
        slow = fmean(closes[-self._slow_period :])

        if fast > slow:
            return StrategyResult(operation=Operation.BUY)

        if fast < slow:
            return StrategyResult(operation=Operation.SELL)

        return StrategyResult(operation=Operation.HOLD)
