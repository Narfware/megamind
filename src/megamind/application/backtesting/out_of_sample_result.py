from dataclasses import dataclass

from megamind.application.backtesting.backtest_result import BacktestResult
from megamind.domain.candle import Candles


@dataclass(frozen=True)
class OutOfSampleResult:
    train: BacktestResult
    test: BacktestResult
    train_candles: Candles  # Velas del tramo de entrenamiento, para el informe
    test_candles: Candles  # Velas del tramo de prueba, para el informe
