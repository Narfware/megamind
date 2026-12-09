from statistics import fmean

from megamind.domain.candle import Candles
from megamind.domain.interfaces.strategy import Operation, Strategy, StrategyResult

NEUTRAL_RSI = 50.0
MAX_RSI = 100.0


class RsiStrategy(Strategy):
    """Reversión a la media: compra bajo sobreventa y vende sobre sobrecompra."""

    def __init__(self, period: int, oversold: float, overbought: float) -> None:
        if period <= 0:
            raise ValueError("El periodo del RSI debe ser positivo")
        if not 0 < oversold < overbought < MAX_RSI:
            raise ValueError("Debe cumplirse 0 < sobreventa < sobrecompra < 100")
        self._period = period
        self._oversold = oversold
        self._overbought = overbought

    @property
    def min_candles(self) -> int:
        # Hacen falta `period` cambios de cierre, y cada cambio sale de dos velas
        return self._period + 1

    def compute(self, candles: Candles) -> StrategyResult:
        candles.require(self.min_candles)
        rsi = self._wilder_rsi(candles.closes())

        if rsi < self._oversold:
            return StrategyResult(operation=Operation.BUY)

        if rsi > self._overbought:
            return StrategyResult(operation=Operation.SELL)

        return StrategyResult(operation=Operation.HOLD)

    def _wilder_rsi(self, closes: list[float]) -> float:
        changes = [
            later - earlier for earlier, later in zip(closes, closes[1:], strict=False)
        ]
        gains = [max(change, 0.0) for change in changes]
        losses = [max(-change, 0.0) for change in changes]

        avg_gain = fmean(gains[: self._period])
        avg_loss = fmean(losses[: self._period])
        smoothing = self._period - 1
        for gain, loss in zip(
            gains[self._period :], losses[self._period :], strict=True
        ):
            avg_gain = (avg_gain * smoothing + gain) / self._period
            avg_loss = (avg_loss * smoothing + loss) / self._period

        return self._rsi_from_averages(avg_gain, avg_loss)

    @staticmethod
    def _rsi_from_averages(avg_gain: float, avg_loss: float) -> float:
        if avg_gain == 0 and avg_loss == 0:
            return NEUTRAL_RSI

        if avg_loss == 0:
            return MAX_RSI

        return MAX_RSI - MAX_RSI / (1 + avg_gain / avg_loss)
