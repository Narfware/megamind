from pathlib import Path

import pytest

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.backtest_result import BacktestResult
from megamind.application.backtesting.backtester import Backtester
from megamind.apps.strategies import STRATEGIES
from megamind.infrastructure.csv_candle_source import CsvCandleSource

# CSV sintético versionado (ver src/tests/data/generate_regression_candles.py)
CANDLES_CSV = Path(__file__).parents[1] / "data" / "regression_daily.csv"
CONFIG = BacktestConfig(
    initial_cash=10_000,
    fee_rate=0.001,
    stop_loss_rate=None,
    position_fraction=1.0,
    trailing_atr=None,
    allow_short=False,
    funding_rate=0.0,
)

# Test de REGRESIÓN, no de cálculo: estos valores se fijaron ejecutando una vez el
# backtest de este commit. No se han calculado a mano. Sirven para detectar cambios
# involuntarios en el motor o en las estrategias.
# Formato: estrategia -> (equity final, número de operaciones)
EXPECTED: dict[str, tuple[float, int]] = {
    "donchian": (17676.93, 4),
    "ichimoku": (17119.77, 3),
    "rsi": (12216.00, 1),
    "sma-100": (14722.98, 4),
    "sma-cross": (18669.68, 4),
    "trend-vote-fast": (16485.22, 9),
    "trend-vote": (13168.59, 1),
}

# trend-vote-slow necesita 300 velas y el backtester pide 2 más de calentamiento
# (301). regression_daily.csv tiene 300, así que no puede correr en él. Alargar el
# CSV movería el resultado de todas las estrategias: queda fuera hasta entonces.
NOT_RUNNABLE_ON_CSV = {"trend-vote-slow"}
REGRESSION_STRATEGIES = sorted(set(STRATEGIES) - NOT_RUNNABLE_ON_CSV)

CHANGED_MESSAGE = (
    "El resultado de {name} sobre regression_daily.csv ha cambiado. Si el cambio "
    "del motor o de la estrategia es intencionado, justifícalo en la PR y actualiza "
    "EXPECTED en test_backtest_regression.py. Si no, es una regresión."
)


class TestBacktestRegression:
    @pytest.mark.parametrize("name", REGRESSION_STRATEGIES)
    def test_strategy_keeps_its_fixed_equity_on_the_regression_csv(
        self, name: str
    ) -> None:
        expected_equity, _ = EXPECTED[name]
        result = self._run(name)

        assert result.final_equity == pytest.approx(expected_equity, abs=0.005), (
            CHANGED_MESSAGE.format(name=name)
        )

    @pytest.mark.parametrize("name", REGRESSION_STRATEGIES)
    def test_strategy_keeps_its_fixed_number_of_trades_on_the_regression_csv(
        self, name: str
    ) -> None:
        _, expected_trades = EXPECTED[name]
        result = self._run(name)

        assert result.number_of_trades() == expected_trades, CHANGED_MESSAGE.format(
            name=name
        )

    def test_every_registered_strategy_has_a_fixed_result(self) -> None:
        assert set(EXPECTED) == set(REGRESSION_STRATEGIES)

    @staticmethod
    def _run(name: str) -> BacktestResult:
        candles = CsvCandleSource(CANDLES_CSV).load()
        return Backtester(STRATEGIES[name](), CONFIG).run(candles)
