from megamind.domain.candle import Candles
from megamind.domain.interfaces.strategy import Operation, Strategy, StrategyResult


class ScriptedStrategy(Strategy):
    """Decide según cuántas velas ve; HOLD si no hay orden para ese momento."""

    def __init__(self, orders: dict[int, Operation]) -> None:
        self._orders = orders
        self.seen: list[int] = []

    @property
    def min_candles(self) -> int:
        return 1

    def compute(self, candles: Candles) -> StrategyResult:
        self.seen.append(len(candles))
        return StrategyResult(self._orders.get(len(candles), Operation.HOLD))
