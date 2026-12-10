from dataclasses import dataclass
from datetime import datetime

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.trade import ExitReason, Trade
from megamind.application.backtesting.trailing_atr import TrailingAtr
from megamind.application.backtesting.trailing_stop import TrailingStop
from megamind.domain.candle import Candle
from megamind.domain.interfaces.strategy import Operation
from megamind.domain.portfolio import Portfolio


@dataclass(frozen=True)
class _Entry:
    time: datetime
    price: float
    invested: float
    stop_price: float | None


@dataclass(frozen=True)
class Outcome:
    final_equity: float
    trades: tuple[Trade, ...]
    equity_curve: tuple[float, ...]


class Simulation:
    """Estado de un backtest: ejecuta órdenes a la apertura de cada vela.

    Cada vela ejecutada puede cerrar la posición por stop (fijo o dinámico). Tras
    un stop no se reentra con BUY hasta que la estrategia emita HOLD o SELL. Ver
    docs/backtesting.md.
    """

    def __init__(self, config: BacktestConfig) -> None:
        self._portfolio = Portfolio(
            config.initial_cash, config.fee_rate, config.position_fraction
        )
        self._stop_loss_rate = config.stop_loss_rate
        self._trailing_atr: TrailingAtr | None = config.trailing_atr
        self._entry: _Entry | None = None
        self._trailing_stop: TrailingStop | None = None
        self._reentry_blocked = False
        self._trades: list[Trade] = []
        self._equity_curve = [config.initial_cash]

    def execute(self, operation: Operation, candle: Candle, atr: float | None) -> None:
        """Ejecuta la orden en la apertura de `candle`, la vela siguiente a la de
        decisión. `atr` es el ATR de la vela de decisión, la última que vio la
        estrategia: nunca el de `candle` ni el de las posteriores."""
        self._raise_trailing_stop(atr)
        # Una posición abierta en velas anteriores se cierra si el mínimo toca el stop
        # y, en ese caso, la orden de la estrategia de esta vela se ignora
        if not self._stop_out(candle):
            self._apply(operation, candle, atr)
        if operation is not Operation.BUY:
            self._reentry_blocked = False
        self._observe(candle)
        self._equity_curve.append(self._portfolio.equity(candle.close))

    def finish(self, last: Candle) -> Outcome:
        """Liquida la posición abierta al cierre de la última vela."""
        self._close(last.timestamp, last.close, ExitReason.END_OF_DATA)
        final_equity = self._portfolio.equity(last.close)
        self._equity_curve[-1] = final_equity
        return Outcome(final_equity, tuple(self._trades), tuple(self._equity_curve))

    def _apply(self, operation: Operation, candle: Candle, atr: float | None) -> None:
        if operation is Operation.BUY:
            self._buy(candle, atr)
        if operation is Operation.SELL:
            self._sell(candle)

    def _buy(self, candle: Candle, atr: float | None) -> None:
        if self._portfolio.is_invested() or self._reentry_blocked:
            return
        invested = self._portfolio.buy(candle.open)
        self._entry = _Entry(
            time=candle.timestamp,
            price=candle.open,
            invested=invested,
            stop_price=self._stop_price_for(candle.open),
        )
        self._trailing_stop = self._new_trailing_stop(candle.open, atr)
        # La compra ocurre en la apertura: su mínimo también puede tocar el stop
        self._stop_out(candle)

    def _sell(self, candle: Candle) -> None:
        self._close(candle.timestamp, candle.open, ExitReason.SIGNAL)

    def _stop_out(self, candle: Candle) -> bool:
        """Cierra la posición si la vela toca el stop. Devuelve si la cerró."""
        exit_price = self._stop_exit_price(candle)
        if exit_price is None:
            return False
        self._close(candle.timestamp, exit_price, self._stop_reason())
        self._reentry_blocked = True
        return True

    def _stop_exit_price(self, candle: Candle) -> float | None:
        if self._trailing_stop is not None:
            return self._trailing_stop.exit_price_for(candle)
        return self._fixed_stop_exit_price(candle)

    def _fixed_stop_exit_price(self, candle: Candle) -> float | None:
        """Precio de salida si el mínimo toca el stop (la apertura si hubo hueco)."""
        if self._entry is None or self._entry.stop_price is None:
            return None
        if candle.low > self._entry.stop_price:
            return None
        return min(candle.open, self._entry.stop_price)

    def _stop_reason(self) -> ExitReason:
        if self._trailing_stop is None:
            return ExitReason.STOP_LOSS
        return ExitReason.TRAILING_STOP

    def _stop_price_for(self, entry_price: float) -> float | None:
        if self._stop_loss_rate is None:
            return None
        return entry_price * (1 - self._stop_loss_rate)

    def _new_trailing_stop(
        self, entry_price: float, atr: float | None
    ) -> TrailingStop | None:
        if self._trailing_atr is None:
            return None
        return TrailingStop(self._trailing_atr.multiplier, entry_price, atr)

    def _raise_trailing_stop(self, atr: float | None) -> None:
        if self._trailing_stop is None:
            return
        self._trailing_stop.update(atr)

    def _observe(self, candle: Candle) -> None:
        if self._trailing_stop is None:
            return
        self._trailing_stop.observe(candle)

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
        self._trailing_stop = None
