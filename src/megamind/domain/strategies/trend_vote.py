from collections.abc import Sequence
from statistics import fmean

from megamind.domain.candle import Candles
from megamind.domain.interfaces.strategy import Operation, Strategy, StrategyResult


class TrendVoteStrategy(Strategy):
    """Cada horizonte vota 1 si el último cierre supera la media de sus cierres.

    Compra si la media de los votos es al menos 0,5; si no, vende. Sin pesos: todos
    los horizontes cuentan igual.
    """

    def __init__(self, horizons: Sequence[int]) -> None:
        self._horizons = tuple(horizons)
        if not self._horizons:
            raise ValueError("Hace falta al menos un horizonte")
        if any(horizon <= 0 for horizon in self._horizons):
            raise ValueError("Todos los horizontes deben ser positivos")
        if len(set(self._horizons)) != len(self._horizons):
            raise ValueError("Los horizontes no pueden repetirse")

    @property
    def min_candles(self) -> int:
        return max(self._horizons)

    def compute(self, candles: Candles) -> StrategyResult:
        candles.require(self.min_candles)
        closes = candles.closes()
        votes = [self._vote(closes, horizon) for horizon in self._horizons]

        if fmean(votes) >= 0.5:
            return StrategyResult(operation=Operation.BUY)

        return StrategyResult(operation=Operation.SELL)

    @staticmethod
    def _vote(closes: list[float], horizon: int) -> int:
        if closes[-1] > fmean(closes[-horizon:]):
            return 1

        return 0
