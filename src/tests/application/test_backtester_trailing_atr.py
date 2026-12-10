from datetime import datetime

import pytest

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.backtest_result import BacktestResult
from megamind.application.backtesting.backtester import Backtester
from megamind.application.backtesting.out_of_sample_backtest import (
    OutOfSampleBacktest,
)
from megamind.application.backtesting.trade import ExitReason
from megamind.application.backtesting.trailing_atr import TrailingAtr
from megamind.domain.interfaces.strategy import Operation
from tests.application.scripted_strategy import ScriptedStrategy
from tests.domain.candles_mother import START, STEP, CandlesMother

# Periodo 1: el ATR de cada vela es su rango verdadero. Multiplicador 2.
# Las órdenes de ScriptedStrategy se indexan por la vela donde se ejecutan, así que
# {2: BUY} compra a la apertura de la vela 2 con el ATR de la vela 1 (4).
TRAILING = BacktestConfig(
    initial_cash=1000,
    fee_rate=0,
    stop_loss_rate=None,
    position_fraction=1.0,
    trailing_atr=TrailingAtr(multiplier=2, period=1),
    allow_short=False,
    funding_rate=0.0,
)

# Las velas 0 y 1 dan el ATR de la compra: la vela 1 tiene rango 4, así que el stop
# inicial de una compra a 102 queda en 102 - 2 * 4 = 94
PREFIX = [(100, 101, 99, 100), (100, 103, 99, 102)]

# Compra a 102 con el ATR de la vela 1 (4) y el máximo 106 de la vela 2 (rango 5).
# Stop de la vela 3: 106 - 2 * 5 = 96. Lo que sigue se calcula sobre esta base.
ENTRY = [(102, 106, 101, 105)]

# Vela 3 con mecha hasta 95 y cierre 100. Su rango verdadero es 25 (atr de la vela 3).
# El stop de la vela 3 es 96: se toca con el mínimo y el cierre queda por encima.
# Si el máximo de la propia vela (120) subiera el stop, saldría a 100 (la apertura);
# si se usara el ATR de la vela 3, el stop se quedaría en 94 y no saldría.
WICK = [(100, 120, 95, 100)]
AFTER_WICK = [(100, 102, 99, 101), (100, 104, 99, 103)]

WICK_PRICES = PREFIX + ENTRY + WICK + AFTER_WICK


def hour(index: int) -> datetime:
    return START + STEP * index


def run(
    orders: dict[int, Operation],
    prices: list[tuple[float, float, float, float]],
    config: BacktestConfig = TRAILING,
) -> BacktestResult:
    candles = CandlesMother.from_open_high_low_close(prices)
    return Backtester(ScriptedStrategy(orders), config).run(candles)


def trade_summary(result: BacktestResult) -> list[tuple]:
    return [
        (
            trade.entry_time,
            trade.exit_time,
            trade.entry_price,
            trade.exit_price,
            round(trade.return_rate, 6),
            trade.exit_reason,
        )
        for trade in result.trades
    ]


class TestBacktesterWithTrailingAtr:
    def test_places_the_initial_stop_at_entry_minus_multiplier_times_the_atr(
        self,
    ) -> None:
        # ATR de la vela 2 = 10 (rango 102-96). Si el stop usara ese ATR, quedaría en
        # 102 - 20 = 82 y no saldría. Con el ATR de la compra, el stop es 94
        prices = PREFIX + [(102, 106, 96, 105), (104, 105, 93, 94)]

        result = run({2: Operation.BUY}, prices)

        # Con el máximo 106 y el ATR 10 el stop calculado sería 86: no baja, queda en
        # 94. La vela 3 baja a 93 y cierra a 94: sale al precio del stop
        assert trade_summary(result) == [
            (hour(2), hour(3), 102, 94, -0.078431, ExitReason.TRAILING_STOP),
        ]
        assert result.final_equity == pytest.approx(1000 * 94 / 102)

    def test_raises_the_stop_with_the_price_and_never_lowers_it(self) -> None:
        # Stop: 94 al comprar; sube a 96, 99 y 102 con el máximo (106, 109, 112).
        # Con la vela 5 el ATR sube a 8 y el stop calculado bajaría a 96: se mantiene
        # en 102. La vela 6 llega a 101 y sale al stop, no a 94 ni a 96
        prices = (
            PREFIX
            + ENTRY
            + [
                (105, 109, 104, 108),
                (108, 112, 107, 111),
                (111, 111, 103, 105),
                (105, 106, 101, 104),
            ]
        )

        result = run({2: Operation.BUY}, prices)

        assert trade_summary(result) == [
            (hour(2), hour(6), 102, 102, 0.0, ExitReason.TRAILING_STOP),
        ]
        assert result.final_equity == pytest.approx(1000)

    def test_stops_out_at_the_stop_when_the_low_touches_it_and_the_close_stays_above(
        self,
    ) -> None:
        result = run({2: Operation.BUY}, WICK_PRICES)

        # Sale a 96 con la mecha, aunque la vela cierre en 100
        assert trade_summary(result) == [
            (hour(2), hour(3), 102, 96, -0.058824, ExitReason.TRAILING_STOP),
        ]
        assert result.final_equity == pytest.approx(1000 * 96 / 102)

    def test_closes_at_the_open_when_the_candle_gaps_below_the_stop(self) -> None:
        # La vela 3 abre en 95, bajo el stop de 96: sale a la apertura (95)
        prices = PREFIX + ENTRY + [(95, 96, 90, 92)]

        result = run({2: Operation.BUY}, prices)

        assert trade_summary(result) == [
            (hour(2), hour(3), 102, 95, -0.068627, ExitReason.TRAILING_STOP),
        ]

    def test_ignores_the_strategy_order_on_the_candle_that_stops_out(self) -> None:
        # Un SELL en la vela 3 vendería a la apertura (100) si no se ignorara
        result = run({2: Operation.BUY, 3: Operation.SELL}, WICK_PRICES)

        assert trade_summary(result) == [
            (hour(2), hour(3), 102, 96, -0.058824, ExitReason.TRAILING_STOP),
        ]

    def test_does_not_buy_again_while_the_strategy_keeps_buying_after_a_stop(
        self,
    ) -> None:
        orders = {2: Operation.BUY, 3: Operation.BUY, 4: Operation.BUY}
        orders[5] = Operation.BUY

        result = run(orders, WICK_PRICES)

        assert trade_summary(result) == [
            (hour(2), hour(3), 102, 96, -0.058824, ExitReason.TRAILING_STOP),
        ]
        assert result.final_equity == pytest.approx(1000 * 96 / 102)

    def test_buys_again_after_the_strategy_holds_following_a_stop(self) -> None:
        orders = {2: Operation.BUY, 3: Operation.BUY, 4: Operation.HOLD}
        orders[5] = Operation.BUY

        result = run(orders, WICK_PRICES)

        # HOLD en la vela 4 desbloquea: la vela 5 compra a 100 con toda la caja
        # (941,18) y se liquida al cierre de la última vela (103): +3 %
        assert trade_summary(result) == [
            (hour(2), hour(3), 102, 96, -0.058824, ExitReason.TRAILING_STOP),
            (hour(5), hour(5), 100, 103, 0.03, ExitReason.END_OF_DATA),
        ]
        assert result.final_equity == pytest.approx(1000 * 96 / 102 * 1.03)

    def test_buys_without_a_stop_while_the_atr_is_not_available(self) -> None:
        # Compra a 100 en la vela 1, cuando aún no hay ATR: no hay stop. La vela 1
        # baja a 90 sin salir; la vela 2 tiene ATR 11 y su stop queda en 79
        prices = [(100, 101, 99, 100), (100, 101, 90, 95), (95, 96, 85, 90)]

        result = run({1: Operation.BUY}, prices)

        assert trade_summary(result) == [
            (hour(1), hour(2), 100, 90, -0.1, ExitReason.END_OF_DATA),
        ]
        assert result.final_equity == pytest.approx(900)

    def test_applies_the_stop_once_the_atr_is_available(self) -> None:
        # Mismo caso: la vela 3 tiene ATR 11 y su mínimo (78) toca el stop de 79
        prices = [
            (100, 101, 99, 100),
            (100, 101, 90, 95),
            (95, 96, 85, 90),
            (90, 90, 78, 80),
        ]

        result = run({1: Operation.BUY}, prices)

        assert trade_summary(result) == [
            (hour(1), hour(3), 100, 79, -0.21, ExitReason.TRAILING_STOP),
        ]
        assert result.final_equity == pytest.approx(790)

    def test_applies_the_fee_to_the_trailing_stop_exit(self) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0.01,
            stop_loss_rate=None,
            position_fraction=1.0,
            trailing_atr=TrailingAtr(multiplier=2, period=1),
            allow_short=False,
            funding_rate=0.0,
        )

        result = run({2: Operation.BUY, 3: Operation.SELL}, WICK_PRICES, config)

        # Compra 1000 * 0.99 / 102 = 9.7059 unidades; sale a 96 con comisión:
        # 9.7059 * 96 * 0.99 = 922.447 (-7,76 %)
        assert trade_summary(result) == [
            (hour(2), hour(3), 102, 96, -0.077553, ExitReason.TRAILING_STOP),
        ]
        assert result.final_equity == pytest.approx(922.447059)

    def test_the_stop_applies_to_the_position_fraction_only(self) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0,
            stop_loss_rate=None,
            position_fraction=0.5,
            trailing_atr=TrailingAtr(multiplier=2, period=1),
            allow_short=False,
            funding_rate=0.0,
        )

        result = run({2: Operation.BUY, 3: Operation.SELL}, WICK_PRICES, config)

        # Invierte 500 a 102 y sale a 96; los 500 de la caja no se tocan
        assert trade_summary(result) == [
            (hour(2), hour(3), 102, 96, -0.058824, ExitReason.TRAILING_STOP),
        ]
        assert result.final_equity == pytest.approx(500 + 500 / 102 * 96)

    def test_compares_against_buy_and_hold_without_the_trailing_stop(self) -> None:
        # Sin órdenes, el benchmark compra a 100 (vela 1) y liquida a 103. No usa el
        # stop dinámico, aunque la vela 3 llegue a 95
        result = run({}, WICK_PRICES)

        assert result.trades == ()
        assert result.buy_and_hold_equity == pytest.approx(1030)


class TestOutOfSampleBacktestWithTrailingAtr:
    def test_the_test_segment_runs_its_own_trailing_stop(self) -> None:
        # Entrenamiento plano (sin stops que mirar) y prueba = WICK_PRICES. Cada tramo
        # calcula su ATR con sus velas: la prueba sale igual que sola, en sus horas
        flat = [(100, 100, 100, 100)] * 6
        candles = CandlesMother.from_open_high_low_close(flat + WICK_PRICES)

        result = OutOfSampleBacktest(
            ScriptedStrategy({2: Operation.BUY, 3: Operation.SELL}), TRAILING
        ).run(candles, train_fraction=0.5)

        assert trade_summary(result.test) == [
            (hour(8), hour(9), 102, 96, -0.058824, ExitReason.TRAILING_STOP),
        ]
