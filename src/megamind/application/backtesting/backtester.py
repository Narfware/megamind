from dataclasses import replace

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.backtest_result import BacktestResult
from megamind.application.backtesting.simulation import Simulation
from megamind.domain.candle import Candles
from megamind.domain.interfaces.strategy import Operation, Strategy


class Backtester:
    """Repite una estrategia sobre velas históricas sin mirar al futuro.

    La estrategia decide con las velas hasta la `i`, y la orden se ejecuta a la
    apertura de la vela `i + 1`. Ver docs/backtesting.md.
    """

    def __init__(self, strategy: Strategy, config: BacktestConfig) -> None:
        self._strategy = strategy
        self._config = config

    def run(self, candles: Candles) -> BacktestResult:
        first_decision = self._strategy.min_candles - 1
        candles.require(first_decision + 2)
        strategy_run = Simulation(self._config)
        for index in range(first_decision, len(candles) - 1):
            operation = self._strategy.compute(candles.up_to(index)).operation
            strategy_run.execute(operation, candles[index + 1])
        outcome = strategy_run.finish(candles.last())

        return BacktestResult(
            initial_cash=self._config.initial_cash,
            final_equity=outcome.final_equity,
            buy_and_hold_equity=self._buy_and_hold_equity(candles, first_decision + 1),
            trades=outcome.trades,
            equity_curve=outcome.equity_curve,
        )

    def _buy_and_hold_equity(self, candles: Candles, first: int) -> float:
        # Mismo tamaño de posición, sin stop loss: solo compara la estrategia
        baseline = Simulation(replace(self._config, stop_loss_rate=None))
        baseline.execute(Operation.BUY, candles[first])
        for index in range(first + 1, len(candles)):
            baseline.execute(Operation.HOLD, candles[index])
        return baseline.finish(candles.last()).final_equity
