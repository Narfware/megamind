from megamind.domain.candle import Candles
from megamind.domain.interfaces.strategy import Operation, Strategy, StrategyResult


class DonchianBreakoutStrategy(Strategy):
    """Compra al romper el máximo de entrada y vende al romper el mínimo de salida.

    Los canales miran solo velas anteriores a la actual: nunca la incluyen.
    """

    def __init__(self, entry_window: int, exit_window: int) -> None:
        if entry_window <= 0 or exit_window <= 0:
            raise ValueError("Las ventanas de entrada y salida deben ser positivas")
        self._entry_window = entry_window
        self._exit_window = exit_window

    @property
    def min_candles(self) -> int:
        return max(self._entry_window, self._exit_window) + 1

    def compute(self, candles: Candles) -> StrategyResult:
        candles.require(self.min_candles)
        close = candles.last().close
        highest_high = max(candles.highs()[-self._entry_window - 1 : -1])
        lowest_low = min(candles.lows()[-self._exit_window - 1 : -1])

        # Ambas rupturas son imposibles a la vez; por prudencia se mira antes la salida.
        if close < lowest_low:
            return StrategyResult(operation=Operation.SELL)

        if close > highest_high:
            return StrategyResult(operation=Operation.BUY)

        return StrategyResult(operation=Operation.HOLD)
