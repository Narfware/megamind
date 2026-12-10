from statistics import fmean

from megamind.domain.candle import Candles


def average_true_range(candles: Candles, period: int) -> list[float | None]:
    """ATR de Wilder de cada vela, calculado solo con las velas hasta ella.

    El elemento `i` usa las velas `0..i`; es None hasta tener `period` rangos
    verdaderos. Python puro: el dominio no importa pandas ni numpy.
    """
    if period <= 0:
        raise ValueError(f"El periodo del ATR debe ser positivo, no {period}")
    atrs: list[float | None] = [None] * len(candles)
    ranges = _true_ranges(candles)
    if len(ranges) < period:
        return atrs

    atr = fmean(ranges[:period])
    atrs[period] = atr
    for index in range(period + 1, len(candles)):
        atr = (atr * (period - 1) + ranges[index - 1]) / period
        atrs[index] = atr
    return atrs


def _true_ranges(candles: Candles) -> list[float]:
    """Rango verdadero de cada vela desde la 1: `ranges[k]` es el de la vela `k + 1`."""
    return [
        max(high - low, abs(high - previous), abs(low - previous))
        for high, low, previous in zip(
            candles.highs()[1:], candles.lows()[1:], candles.closes()[:-1], strict=True
        )
    ]
