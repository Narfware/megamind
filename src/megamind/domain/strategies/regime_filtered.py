from megamind.domain.candle import Candles
from megamind.domain.indicators.adx import (
    average_directional_index,
    minimum_candles,
)
from megamind.domain.interfaces.strategy import Operation, Strategy, StrategyResult


class RegimeFilteredStrategy(Strategy):
    """Bloquea las compras de otra estrategia si no hay tendencia clara.

    Un BUY con ADX por debajo del umbral se convierte en HOLD. Las salidas (SELL)
    y los HOLD pasan sin tocar: el filtro nunca retiene una posición abierta.
    """

    def __init__(self, strategy: Strategy, adx_period: int, min_adx: float) -> None:
        if adx_period <= 0:
            raise ValueError("El periodo del ADX debe ser positivo")
        if min_adx <= 0:
            raise ValueError("El umbral del ADX debe ser positivo")
        self._strategy = strategy
        self._adx_period = adx_period
        self._min_adx = min_adx

    @property
    def min_candles(self) -> int:
        return max(self._strategy.min_candles, minimum_candles(self._adx_period))

    def compute(self, candles: Candles) -> StrategyResult:
        candles.require(self.min_candles)
        result = self._strategy.compute(candles)
        if result.operation != Operation.BUY:
            return result
        if self._is_trending(candles):
            return result
        return StrategyResult(operation=Operation.HOLD)

    def _is_trending(self, candles: Candles) -> bool:
        adx = average_directional_index(candles, self._adx_period)
        return adx >= self._min_adx
