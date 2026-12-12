from dataclasses import dataclass
from datetime import datetime

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.open_trade import Entry, OpenTrade
from megamind.application.backtesting.stops import FixedStop, Stop, TrailingStop
from megamind.application.backtesting.trade import ExitReason, Trade
from megamind.domain.candle import Candle
from megamind.domain.interfaces.strategy import Operation
from megamind.domain.portfolio import Portfolio
from megamind.domain.side import Side
from megamind.domain.stop_rules import stop_rules_for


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
        self._config = config
        self._portfolio = Portfolio(
            config.initial_cash,
            config.fee_rate,
            config.position_fraction,
            config.funding_rate,
        )
        self._trade: OpenTrade | None = None
        # Señal que se ignora tras un stop o una liquidación, hasta HOLD o la contraria
        self._blocked: Operation | None = None
        self._trades: list[Trade] = []
        self._equity_curve = [config.initial_cash]

    def execute(self, operation: Operation, candle: Candle, atr: float | None) -> None:
        """Ejecuta la orden en la apertura de `candle`, la vela siguiente a la de
        decisión. `atr` es el ATR de la vela de decisión, la última que vio la
        estrategia: nunca el de `candle` ni el de las posteriores."""
        # Un corto que venía abierto paga la financiación al abrir esta vela
        self._portfolio.charge_funding(candle.open)
        if self._trade is not None:
            self._trade.update_stop(atr)
        # Una posición abierta en velas anteriores se cierra si el mínimo toca el stop
        # y, en ese caso, la orden de la estrategia de esta vela se ignora
        if not self._stop_out(candle):
            self._apply(operation, candle, atr)
        if operation is not self._blocked:
            self._blocked = None
        if self._trade is not None:
            self._trade.observe(candle)
        self._equity_curve.append(self._portfolio.equity(candle.close))

    def finish(self, last: Candle) -> Outcome:
        """Liquida la posición abierta al cierre de la última vela."""
        self._close(last.timestamp, last.close, ExitReason.END_OF_DATA)
        final_equity = self._portfolio.equity(last.close)
        self._equity_curve[-1] = final_equity
        return Outcome(final_equity, tuple(self._trades), tuple(self._equity_curve))

    def _apply(self, operation: Operation, candle: Candle, atr: float | None) -> None:
        if operation is self._blocked:
            return
        if operation is Operation.BUY:
            self._buy(candle, atr)
        if operation is Operation.SELL:
            self._sell(candle, atr)

    def _buy(self, candle: Candle, atr: float | None) -> None:
        if self._portfolio.side() is Side.LONG:
            return
        # Con un corto abierto, BUY lo cierra y abre el largo en la misma apertura
        self._close(candle.timestamp, candle.open, ExitReason.SIGNAL)
        self._open(Side.LONG, candle, atr)

    def _sell(self, candle: Candle, atr: float | None) -> None:
        if self._portfolio.side() is Side.SHORT:
            return
        # Con un largo abierto, SELL lo cierra; con la caja libre, abre un corto
        self._close(candle.timestamp, candle.open, ExitReason.SIGNAL)
        if self._config.allow_short:
            self._open(Side.SHORT, candle, atr)

    def _open(self, side: Side, candle: Candle, atr: float | None) -> None:
        invested = self._portfolio.open(side, candle.open)
        if invested == 0:
            return
        self._trade = OpenTrade(
            Entry(side, candle.timestamp, candle.open, invested, self._config.fee_rate),
            self._new_stop(side, candle.open, atr),
        )
        # La apertura ocurre a ese precio: su extremo también puede tocar el stop
        self._stop_out(candle)

    def _stop_out(self, candle: Candle) -> bool:
        """Cierra la posición si la vela toca el stop. Devuelve si la cerró."""
        if self._trade is None:
            return False
        exit_ = self._trade.exit_for(candle, self._portfolio.liquidation_price())
        if exit_ is None:
            return False
        self._blocked = self._trade.reentry_signal()
        self._close(candle.timestamp, exit_.price, exit_.reason)
        return True

    def _new_stop(self, side: Side, entry_price: float, atr: float | None) -> Stop:
        rules = stop_rules_for(side)
        if self._config.trailing_atr is not None:
            return TrailingStop(
                rules, self._config.trailing_atr.multiplier, entry_price, atr
            )
        if self._config.stop_loss_rate is not None:
            return FixedStop(
                rules, rules.fixed_level(entry_price, self._config.stop_loss_rate)
            )
        return FixedStop(rules, rules.unset_level)

    def _close(self, time: datetime, price: float, reason: ExitReason) -> None:
        if self._trade is None:
            return
        proceeds = self._portfolio.close(price)
        self._trades.append(self._trade.close(time, price, reason, proceeds))
        self._trade = None
