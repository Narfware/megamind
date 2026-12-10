from megamind.domain.candle import Candle


class TrailingStop:
    """Stop que sigue al máximo alcanzado, `multiplier` ATR por debajo.

    Solo sube: nunca baja. Si al comprar aún no hay ATR, no hay stop hasta que
    lo haya. Ver docs/backtesting.md.
    """

    def __init__(
        self, multiplier: float, entry_price: float, atr: float | None
    ) -> None:
        self._multiplier = multiplier
        self._peak = entry_price
        self._level: float | None = None
        self.update(atr)

    def update(self, atr: float | None) -> None:
        """Sube el stop al máximo menos `multiplier` ATR, si queda más alto."""
        if atr is None:
            return
        candidate = self._peak - self._multiplier * atr
        if self._level is not None and candidate <= self._level:
            return
        self._level = candidate

    def observe(self, candle: Candle) -> None:
        """Registra el máximo de una vela ya ejecutada, nunca de la que se evalúa."""
        self._peak = max(self._peak, candle.high)

    def exit_price_for(self, candle: Candle) -> float | None:
        """Precio de salida si el mínimo toca el stop: la apertura si hubo hueco."""
        if self._level is None:
            return None
        if candle.low > self._level:
            return None
        return min(candle.open, self._level)
