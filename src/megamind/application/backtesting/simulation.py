from dataclasses import dataclass
from datetime import datetime

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.trade import ExitReason, Trade
from megamind.domain.candle import Candle
from megamind.domain.interfaces.strategy import Operation
from megamind.domain.portfolio import Portfolio


@dataclass(frozen=True)
class _Entry:
    time: datetime
    price: float
    invested: float


@dataclass(frozen=True)
class Outcome:
    final_equity: float
    trades: tuple[Trade, ...]
    equity_curve: tuple[float, ...]


class Simulation:
    """Estado de un backtest: ejecuta órdenes a la apertura de cada vela."""

    def __init__(self, config: BacktestConfig) -> None:
        self._portfolio = Portfolio(
            config.initial_cash, config.fee_rate, config.position_fraction
        )
        self._entry: _Entry | None = None
        self._trades: list[Trade] = []
        self._equity_curve = [config.initial_cash]

    def execute(self, operation: Operation, candle: Candle) -> None:
        if operation is Operation.BUY:
            self._buy(candle)
        if operation is Operation.SELL:
            self._sell(candle)
        self._equity_curve.append(self._portfolio.equity(candle.close))

    def finish(self, last: Candle) -> Outcome:
        """Liquida la posición abierta al cierre de la última vela."""
        self._close(last.timestamp, last.close, ExitReason.END_OF_DATA)
        final_equity = self._portfolio.equity(last.close)
        self._equity_curve[-1] = final_equity
        return Outcome(final_equity, tuple(self._trades), tuple(self._equity_curve))

    def _buy(self, candle: Candle) -> None:
        if self._portfolio.is_invested():
            return
        invested = self._portfolio.buy(candle.open)
        self._entry = _Entry(candle.timestamp, candle.open, invested)

    def _sell(self, candle: Candle) -> None:
        self._close(candle.timestamp, candle.open, ExitReason.SIGNAL)

    def _close(self, time: datetime, price: float, reason: ExitReason) -> None:
        if self._entry is None:
            return
        proceeds = self._portfolio.sell(price)
        self._trades.append(
            Trade(
                entry_time=self._entry.time,
                exit_time=time,
                entry_price=self._entry.price,
                exit_price=price,
                return_rate=proceeds / self._entry.invested - 1,
                exit_reason=reason,
            )
        )
        self._entry = None
