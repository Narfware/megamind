from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.backtest_result import BacktestResult
from megamind.application.backtesting.backtester import Backtester
from megamind.application.backtesting.out_of_sample_result import OutOfSampleResult
from megamind.domain.candle import Candles
from megamind.domain.errors import InsufficientCandles, SegmentTooShort
from megamind.domain.interfaces.strategy import Strategy

TRAIN = "entrenamiento"
TEST = "prueba"


class OutOfSampleBacktest:
    """Ejecuta una estrategia sobre un tramo de entrenamiento y otro de prueba.

    Cada tramo se backtestea por separado, con sus propias velas y su propio
    calentamiento: el tramo de prueba nunca usa velas del de entrenamiento. Ver
    docs/backtesting.md.
    """

    def __init__(self, strategy: Strategy, config: BacktestConfig) -> None:
        self._strategy = strategy
        self._config = config

    def run(self, candles: Candles, train_fraction: float) -> OutOfSampleResult:
        train, test = candles.split(train_fraction)
        return OutOfSampleResult(
            train=self._run_segment(train, TRAIN),
            test=self._run_segment(test, TEST),
            train_candles=train,
            test_candles=test,
        )

    def _run_segment(self, candles: Candles, segment: str) -> BacktestResult:
        try:
            return Backtester(self._strategy, self._config).run(candles)
        except InsufficientCandles as error:
            raise SegmentTooShort(segment, error.required, error.received) from error
