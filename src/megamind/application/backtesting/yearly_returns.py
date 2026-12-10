from dataclasses import dataclass

from megamind.application.backtesting.backtest_result import BacktestResult
from megamind.domain.candle import Candles


@dataclass(frozen=True)
class YearlyReturn:
    year: int
    strategy_return: float
    buy_and_hold_return: float
    partial: bool  # Primer o último año del periodo: no es un año natural completo


@dataclass(frozen=True)
class _YearEnd:
    year: int
    strategy_equity: float
    buy_and_hold_equity: float


def yearly_returns(
    candles: Candles, result: BacktestResult
) -> tuple[YearlyReturn, ...]:
    """Rentabilidad de cada año natural (UTC) de una sola ejecución continua.

    Cada año parte del equity con el que cerró el anterior (el primero, de la caja
    inicial), así que encadenar los años da la rentabilidad total. Ver
    docs/backtesting.md.
    """
    year_ends = _year_ends(candles, result)
    first_year = year_ends[0].year
    last_year = year_ends[-1].year
    returns = []
    previous_strategy = result.initial_cash
    previous_benchmark = result.initial_cash
    for end in year_ends:
        returns.append(
            YearlyReturn(
                year=end.year,
                strategy_return=end.strategy_equity / previous_strategy - 1,
                buy_and_hold_return=end.buy_and_hold_equity / previous_benchmark - 1,
                partial=end.year in (first_year, last_year),
            )
        )
        previous_strategy = end.strategy_equity
        previous_benchmark = end.buy_and_hold_equity
    return tuple(returns)


def _year_ends(candles: Candles, result: BacktestResult) -> list[_YearEnd]:
    """Último punto de la curva de cada año.

    Las curvas cubren las últimas velas: el punto `i` es el de la vela
    `len(candles) - len(curve) + i`, porque la curva arranca en la primera decisión.
    """
    moments = candles.timestamps()[len(candles) - len(result.equity_curve) :]
    ends: dict[int, _YearEnd] = {}
    for moment, strategy, benchmark in zip(
        moments, result.equity_curve, result.buy_and_hold_curve, strict=True
    ):
        ends[moment.year] = _YearEnd(moment.year, strategy, benchmark)
    return list(ends.values())
