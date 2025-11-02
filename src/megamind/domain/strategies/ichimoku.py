from megamind.domain.interfaces.ichimoku_calculator import IchimokuCalculator
from megamind.domain.interfaces.strategy import Operation, Strategy, StrategyResult
from megamind.domain.candle import Candles


class IchimokuStrategy(Strategy):
    def __init__(self, calculator: IchimokuCalculator):
        self._calculator = calculator

    def compute(self, candles: Candles) -> StrategyResult:
        result = self._calculator.compute(candles)

        if result.is_close_above_cloud:
            return StrategyResult(operation=Operation.BUY)

        if result.is_close_under_cloud:
            return StrategyResult(operation=Operation.SELL)

        return StrategyResult(operation=Operation.HOLD)
