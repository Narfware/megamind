from dataclasses import dataclass
from datetime import datetime, timedelta
from itertools import accumulate
from math import sqrt
from statistics import fmean, stdev

from megamind.application.backtesting.trade import Trade
from megamind.domain.side import Side

# Año de la anualización: 365 días naturales, como el √365 de la métrica diaria
YEAR = timedelta(days=365)


@dataclass(frozen=True)
class BacktestResult:
    initial_cash: float
    final_equity: float
    buy_and_hold_equity: float
    buy_and_hold_curve: tuple[float, ...]
    trades: tuple[Trade, ...]
    equity_curve: tuple[float, ...]
    curve_times: tuple[datetime, ...]  # Un instante por punto de ambas curvas

    def total_return(self) -> float:
        return self.final_equity / self.initial_cash - 1

    def buy_and_hold_return(self) -> float:
        return self.buy_and_hold_equity / self.initial_cash - 1

    def number_of_trades(self) -> int:
        return len(self.trades)

    def number_of_trades_on(self, side: Side) -> int:
        return sum(trade.side is side for trade in self.trades)

    def win_rate(self) -> float:
        if not self.trades:
            return 0.0
        return sum(trade.is_winner() for trade in self.trades) / len(self.trades)

    def average_return_per_trade(self) -> float | None:
        if not self.trades:
            return None
        return fmean(trade.return_rate for trade in self.trades)

    def average_fees_per_trade(self) -> float | None:
        if not self.trades:
            return None
        return fmean(trade.fees for trade in self.trades)

    def max_drawdown(self) -> float:
        return _max_drawdown(self.equity_curve)

    def buy_and_hold_max_drawdown(self) -> float:
        return _max_drawdown(self.buy_and_hold_curve)

    def sharpe_ratio(self) -> float | None:
        return _sharpe(self.equity_curve, self.years())

    def buy_and_hold_sharpe_ratio(self) -> float | None:
        return _sharpe(self.buy_and_hold_curve, self.years())

    def sharpe_standard_error(self) -> float:
        """Error estándar aproximado del Sharpe anualizado: 1 / √años."""
        return 1 / sqrt(self.years())

    def years(self) -> float:
        return (self.curve_times[-1] - self.curve_times[0]) / YEAR


def _max_drawdown(curve: tuple[float, ...]) -> float:
    peaks = accumulate(curve, max)
    return max((peak - value) / peak for peak, value in zip(peaks, curve, strict=True))


def _sharpe(curve: tuple[float, ...], years: float) -> float | None:
    """Media sobre desviación de los retornos entre puntos, sin tasa libre de riesgo.

    La anualización usa los periodos reales de la curva (retornos por año), así que
    sirve para velas de cualquier intervalo. Con menos de dos retornos no hay
    desviación muestral y el Sharpe no está disponible.
    """
    returns = _returns(curve)
    if len(returns) < 2:
        return None
    deviation = stdev(returns)
    if deviation == 0:
        return 0.0
    periods_per_year = len(returns) / years
    return fmean(returns) / deviation * sqrt(periods_per_year)


def _returns(curve: tuple[float, ...]) -> list[float]:
    return [
        current / previous - 1
        for previous, current in zip(curve, curve[1:], strict=False)
    ]
