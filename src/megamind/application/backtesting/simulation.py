from dataclasses import dataclass
from datetime import datetime

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.trade import Trade
from megamind.domain.candle import Candle
from megamind.domain.interfaces.strategy import Operation
from megamind.domain.portfolio import Portfolio


@dataclass(frozen=True)
class _Entry:
    time: datetime
    price: float
    cash: float


@dataclass(frozen=True)
class Outcome:
    final_equity: float
    trades: tuple[Trade, ...]
    equity_curve: tuple[float, ...]


class Simulation:
    """Estado de un backtest: ejecuta órdenes a la apertura de cada vela."""

    def __init__(self, config: BacktestConfig) -> None:
        self._portfolio = Portfolio(config.initial_cash, config.fee_rate)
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
        self._sell_at(last.timestamp, last.close)
        final_equity = self._portfolio.equity(last.close)
        self._equity_curve[-1] = final_equity
        return Outcome(final_equity, tuple(self._trades), tuple(self._equity_curve))

    def _buy(self, candle: Candle) -> None:
        if self._portfolio.is_invested():
            return
        cash = self._portfolio.equity(candle.open)
        self._entry = _Entry(candle.timestamp, candle.open, cash)
        self._portfolio.buy(candle.open)

    def _sell(self, candle: Candle) -> None:
        self._sell_at(candle.timestamp, candle.open)

    def _sell_at(self, time: datetime, price: float) -> None:
        if self._entry is None:
            return
        self._portfolio.sell(price)
        cash = self._portfolio.equity(price)
        self._trades.append(
            Trade(
                entry_time=self._entry.time,
                exit_time=time,
                entry_price=self._entry.price,
                exit_price=price,
                return_rate=cash / self._entry.cash - 1,
            )
        )
        self._entry = None
