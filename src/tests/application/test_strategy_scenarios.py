import pytest

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.backtest_result import BacktestResult
from megamind.application.backtesting.backtester import Backtester
from megamind.application.backtesting.trade import ExitReason
from megamind.apps.strategies import STRATEGIES
from megamind.domain.candle import Candles
from tests.domain.candles_mother import CandlesMother

# Comportamiento de las estrategias del registro ejecutadas con el Backtester (sin
# stops, comisión del 0,1 %, toda la caja). Las expectativas de cada escenario se
# escribieron antes de ejecutar los tests, a partir de la regla de cada estrategia.
CONFIG = BacktestConfig(
    initial_cash=10_000,
    fee_rate=0.001,
    stop_loss_rate=None,
    position_fraction=1.0,
    trailing_atr=None,
    allow_short=False,
    funding_rate=0.0,
)
# 200 velas: sobra para el calentamiento de Ichimoku (78)
LENGTH = 200
INITIAL_CASH = CONFIG.initial_cash
# Estrategias de tendencia: solo compran con el precio por encima de su referencia
TREND_STRATEGIES = ("ichimoku", "sma-cross", "donchian")


def run(name: str, candles: Candles) -> BacktestResult:
    return Backtester(STRATEGIES[name](), CONFIG).run(candles)


class TestSustainedFall:
    # Caída de 300 a 101. Ichimoku, SMA y Donchian miden el precio contra una
    # referencia que va por detrás de él: en una caída el cierre queda siempre por
    # debajo, así que nunca hay BUY y no se abre posición. El equity queda en caja.
    @pytest.mark.parametrize("name", TREND_STRATEGIES)
    def test_trend_strategy_never_opens_a_position_when_price_falls(
        self, name: str
    ) -> None:
        result = run(name, CandlesMother.sustained_fall(LENGTH))

        assert result.trades == ()
        assert result.final_equity == INITIAL_CASH

    # RSI es de reversión y con solo bajadas el RSI de Wilder vale 0 (no hay
    # ganancias): por debajo de 30, así que compra en la primera decisión (vela 15).
    # Nunca llega a 70, no vende, y la posición se cierra al último cierre con
    # pérdida. No es un fallo: es lo que hace una estrategia de reversión sin stop.
    def test_rsi_buys_into_the_fall_and_keeps_the_loss(self) -> None:
        result = run("rsi", CandlesMother.sustained_fall(LENGTH))

        assert len(result.trades) == 1
        trade = result.trades[0]
        assert trade.exit_reason is ExitReason.END_OF_DATA
        assert trade.return_rate < 0
        assert result.final_equity < INITIAL_CASH


class TestSustainedRise:
    # Subida de 100 a 299. Con el precio siempre encima de su referencia, Ichimoku,
    # SMA y Donchian compran una vez y no vuelven a romper a la baja: una operación,
    # que se cierra al último cierre con beneficio.
    @pytest.mark.parametrize("name", TREND_STRATEGIES)
    def test_trend_strategy_buys_once_and_ends_with_profit(self, name: str) -> None:
        result = run(name, CandlesMother.sustained_rise(LENGTH))

        assert len(result.trades) == 1
        trade = result.trades[0]
        assert trade.exit_reason is ExitReason.END_OF_DATA
        assert trade.is_winner()
        assert result.final_equity > INITIAL_CASH

    # RSI de Wilder vale 100 sin pérdidas: sobrecompra, SELL, pero sin posición que
    # vender. Una estrategia de reversión se queda fuera de una subida limpia.
    def test_rsi_stays_out_when_price_rises_steadily(self) -> None:
        result = run("rsi", CandlesMother.sustained_rise(LENGTH))

        assert result.trades == ()
        assert result.final_equity == INITIAL_CASH


class TestSidewaysRange:
    # Oscila entre 100 y 110. Donchian compra solo si el cierre supera el máximo de
    # las 20 velas anteriores, y ese máximo es 110 tras el primer ciclo: el cierre
    # nunca lo rebasa. Vende si baja del mínimo de 10 velas, pero sin posición no
    # hay nada que vender. Sin ruptura, sin operación.
    def test_donchian_does_not_trade_inside_the_range(self) -> None:
        result = run("donchian", CandlesMother.sideways_range(LENGTH))

        assert result.trades == ()
        assert result.final_equity == INITIAL_CASH

    # SMA rápida (10) y lenta (30) se cruzan una y otra vez en un rango: compra y
    # vende en cada cruce. Esperamos varias operaciones (látigo) y, por las
    # comisiones, un equity final por debajo de la caja inicial.
    def test_sma_cross_whipsaws_in_the_range(self) -> None:
        result = run("sma-cross", CandlesMother.sideways_range(LENGTH))

        assert result.number_of_trades() >= 2
        assert result.final_equity < INITIAL_CASH

    # Ichimoku compara el cierre con una nube cuyo borde queda cerca del punto medio
    # del rango: el cierre la cruza a un lado y a otro. Esperamos varias operaciones
    # (látigo), y que el resultado no sea una ganancia limpia.
    def test_ichimoku_whipsaws_around_the_cloud_in_the_range(self) -> None:
        result = run("ichimoku", CandlesMother.sideways_range(LENGTH))

        assert result.number_of_trades() >= 2
        assert result.final_equity < INITIAL_CASH

    # Predicción previa, falsada: esperábamos que RSI comprara cerca del suelo y
    # vendiera cerca del techo. Pero el RSI de Wilder de 14 velas, con oscilaciones
    # de 10 puntos en ciclos de 20 velas, queda entre 32 y 74: nunca baja de 30, así
    # que nunca hay BUY. Es comportamiento real de la estrategia con este escenario,
    # no un fallo del código. El escenario no ejercita la regla de compra de RSI en
    # un rango suave; esa regla se cubre con la caída sostenida.
    def test_rsi_stays_out_because_its_oversold_level_is_never_reached(self) -> None:
        result = run("rsi", CandlesMother.sideways_range(LENGTH))

        assert result.trades == ()
        assert result.final_equity == INITIAL_CASH
