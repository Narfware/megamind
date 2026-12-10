from megamind.domain.candle import Candle


def true_range(previous: Candle, current: Candle) -> float:
    """Rango verdadero de `current`: su rango, o la distancia desde el cierre anterior
    si la vela abre con hueco y ese salto es mayor."""
    return max(
        current.high - current.low,
        abs(current.high - previous.close),
        abs(current.low - previous.close),
    )
