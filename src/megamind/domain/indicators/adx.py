from dataclasses import dataclass
from statistics import fmean

from megamind.domain.candle import Candle, Candles

HUNDRED = 100.0


@dataclass(frozen=True)
class _Movement:
    true_range: float
    plus_dm: float
    minus_dm: float


def minimum_candles(period: int) -> int:
    # El primer DX sale en la vela `period` y el primer ADX promedia `period` DX
    return 2 * period


def average_directional_index(candles: Candles, period: int) -> float:
    """ADX de Wilder de la última vela, calculado solo con las velas dadas."""
    if period <= 0:
        raise ValueError("El periodo del ADX debe ser positivo")
    candles.require(minimum_candles(period))

    movements = _movements(candles)
    true_ranges = _wilder_sums([move.true_range for move in movements], period)
    plus_dms = _wilder_sums([move.plus_dm for move in movements], period)
    minus_dms = _wilder_sums([move.minus_dm for move in movements], period)
    dxs = [
        _dx(true_range, plus_dm, minus_dm)
        for true_range, plus_dm, minus_dm in zip(
            true_ranges, plus_dms, minus_dms, strict=True
        )
    ]

    adx = fmean(dxs[:period])
    for dx in dxs[period:]:
        adx = (adx * (period - 1) + dx) / period
    return adx


def _movements(candles: Candles) -> list[_Movement]:
    items = list(candles)
    return [
        _movement(previous, current)
        for previous, current in zip(items, items[1:], strict=False)
    ]


def _movement(previous: Candle, current: Candle) -> _Movement:
    up = current.high - previous.high
    down = previous.low - current.low
    true_range = max(
        current.high - current.low,
        abs(current.high - previous.close),
        abs(current.low - previous.close),
    )
    return _Movement(
        true_range=true_range,
        plus_dm=_directional_move(up, down),
        minus_dm=_directional_move(down, up),
    )


def _directional_move(move: float, opposite: float) -> float:
    if move <= opposite or move <= 0:
        return 0.0
    return move


def _wilder_sums(values: list[float], period: int) -> list[float]:
    """Suma suavizada de Wilder: arranca con la suma de los `period` primeros."""
    sums = [sum(values[:period])]
    for value in values[period:]:
        sums.append(sums[-1] - sums[-1] / period + value)
    return sums


def _dx(true_range: float, plus_dm: float, minus_dm: float) -> float:
    if true_range == 0:
        return 0.0
    plus_di = HUNDRED * plus_dm / true_range
    minus_di = HUNDRED * minus_dm / true_range
    if plus_di + minus_di == 0:
        return 0.0
    return HUNDRED * abs(plus_di - minus_di) / (plus_di + minus_di)
