from dataclasses import replace

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.backtest_result import BacktestResult
from megamind.application.backtesting.simulation import Outcome, Simulation
from megamind.domain.candle import Candles
from megamind.domain.indicators.atr import average_true_range
from megamind.domain.interfaces.strategy import Operation, Strategy


class Backtester:
    """Repite una estrategia sobre velas históricas sin mirar al futuro.

    La estrategia decide en la vela `i` con `candles.up_to(i)`, y la orden se ejecuta
    a la apertura de la vela `i + 1`. Ver docs/backtesting.md.
    """

    def __init__(self, strategy: Strategy, config: BacktestConfig) -> None:
        self._strategy = strategy
        self._config = config

    def run(self, candles: Candles) -> BacktestResult:
        first_decision = self._strategy.min_candles - 1
        candles.require(first_decision + 2)
        atrs = self._atrs(candles)
        strategy_run = Simulation(self._config)
        for index in range(first_decision, len(candles) - 1):
            operation = self._strategy.compute(candles.up_to(index)).operation
            strategy_run.execute(operation, candles[index + 1], atrs[index])
        outcome = strategy_run.finish(candles.last())
        buy_and_hold = self._buy_and_hold(candles, first_decision + 1)

        return BacktestResult(
            initial_cash=self._config.initial_cash,
            final_equity=outcome.final_equity,
            buy_and_hold_equity=buy_and_hold.final_equity,
            buy_and_hold_curve=buy_and_hold.equity_curve,
            trades=outcome.trades,
            equity_curve=outcome.equity_curve,
            curve_times=tuple(candles.timestamps()[first_decision:]),
        )

    def _atrs(self, candles: Candles) -> list[float | None]:
        """ATR de cada vela, calculado una vez. El de la vela `i` solo ve hasta `i`."""
        if self._config.trailing_atr is None:
            return [None] * len(candles)
        return average_true_range(candles, self._config.trailing_atr.period)

    def _buy_and_hold(self, candles: Candles, first: int) -> Outcome:
        # Mismo tamaño de posición, sin stops: solo compara la estrategia
        baseline = Simulation(
            replace(self._config, stop_loss_rate=None, trailing_atr=None)
        )
        baseline.execute(Operation.BUY, candles[first], None)
        for index in range(first + 1, len(candles)):
            baseline.execute(Operation.HOLD, candles[index], None)
        return baseline.finish(candles.last())
