from datetime import datetime

import pytest

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.backtester import Backtester
from megamind.application.backtesting.trade import ExitReason, Trade
from megamind.domain.errors import InsufficientCandles
from megamind.domain.interfaces.strategy import Operation
from tests.application.scripted_strategy import ScriptedStrategy
from tests.domain.candles_mother import START, STEP, CandlesMother

# Apertura y cierre de cada vela. Las órdenes se ejecutan a la apertura.
PRICES = [(100, 100), (100, 105), (110, 115), (120, 118), (90, 95), (80, 70)]
NO_FEES = BacktestConfig(
    initial_cash=1000,
    fee_rate=0,
    stop_loss_rate=None,
    position_fraction=1.0,
    trailing_atr=None,
    allow_short=False,
    funding_rate=0.0,
)
WITH_STOP = BacktestConfig(
    initial_cash=1000,
    fee_rate=0,
    stop_loss_rate=0.05,
    position_fraction=1.0,
    trailing_atr=None,
    allow_short=False,
    funding_rate=0.0,
)
# Compra a 100 y el stop queda en 95 (5 %)
STOP_PRICES = [(100, 100), (100, 102), (101, 94), (94, 96)]


def hour(index: int) -> datetime:
    return START + STEP * index


def assert_single_trade(
    trades: tuple[Trade, ...],
    entry_time: datetime,
    exit_time: datetime,
    entry: float,
    exit_: float,
    return_rate: float,
    exit_reason: ExitReason,
) -> None:
    assert len(trades) == 1
    trade = trades[0]
    assert (trade.entry_time, trade.exit_time) == (entry_time, exit_time)
    assert (trade.entry_price, trade.exit_price) == (entry, exit_)
    assert trade.return_rate == pytest.approx(return_rate)
    assert trade.exit_reason is exit_reason


class TestBacktester:
    def test_does_nothing_when_the_strategy_never_operates(self) -> None:
        result = self._run({}, NO_FEES)

        assert result.final_equity == 1000
        assert result.trades == ()
        assert result.equity_curve == (1000,) * 6
        assert result.total_return() == 0
        assert result.win_rate() == 0

    def test_buys_and_sells_at_the_open_of_the_next_candle(self) -> None:
        result = self._run({1: Operation.BUY, 3: Operation.SELL}, NO_FEES)

        assert_single_trade(
            result.trades,
            hour(1),
            hour(3),
            entry=100,
            exit_=120,
            return_rate=0.2,
            exit_reason=ExitReason.SIGNAL,
        )
        assert result.final_equity == 1200
        assert result.equity_curve == (1000, 1050, 1150, 1200, 1200, 1200)
        assert result.total_return() == pytest.approx(0.2)

    def test_applies_the_fee_on_every_buy_and_sell(self) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0.01,
            stop_loss_rate=None,
            position_fraction=1.0,
            trailing_atr=None,
            allow_short=False,
            funding_rate=0.0,
        )

        result = self._run({1: Operation.BUY, 3: Operation.SELL}, config)

        # 1000 * 0.99 / 100 = 9.9 unidades; 9.9 * 120 * 0.99 = 1176.12
        assert result.final_equity == pytest.approx(1176.12)
        assert result.trades[0].return_rate == pytest.approx(0.17612)

    def test_records_the_fees_as_a_share_of_the_invested_capital(self) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0.01,
            stop_loss_rate=None,
            position_fraction=1.0,
            trailing_atr=None,
            allow_short=False,
            funding_rate=0.0,
        )

        result = self._run({1: Operation.BUY, 3: Operation.SELL}, config)

        # Entrada: 1000 * 0,01 = 10. Salida: 9,9 unidades * 120 * 0,01 = 11,88
        assert result.trades[0].fees == pytest.approx(0.02188)

    def test_closes_an_open_position_at_the_last_close(self) -> None:
        result = self._run({1: Operation.BUY}, NO_FEES)

        assert_single_trade(
            result.trades,
            hour(1),
            hour(5),
            entry=100,
            exit_=70,
            return_rate=-0.3,
            exit_reason=ExitReason.END_OF_DATA,
        )
        assert result.final_equity == 700

    def test_ignores_buy_orders_while_invested_and_sell_orders_while_out(self) -> None:
        orders = {1: Operation.SELL, 2: Operation.BUY, 3: Operation.BUY}

        result = self._run(orders, NO_FEES)

        assert [trade.entry_time for trade in result.trades] == [hour(2)]

    def test_measures_the_maximum_drawdown_from_the_highest_equity(self) -> None:
        result = self._run({1: Operation.BUY}, NO_FEES)

        # Sube a 1180 con el cierre de la vela 3 y acaba liquidado en 700
        assert result.max_drawdown() == pytest.approx((1180 - 700) / 1180)

    def test_computes_the_win_rate_over_the_closed_trades(self) -> None:
        orders = {1: Operation.BUY, 3: Operation.SELL, 4: Operation.BUY}
        orders[5] = Operation.SELL

        result = self._run(orders, NO_FEES)

        assert result.number_of_trades() == 2
        assert result.win_rate() == 0.5

    def test_compares_against_buying_on_the_first_decision_and_holding(self) -> None:
        result = self._run({}, NO_FEES)

        # Compra a la apertura de la vela 1 (100) y liquida al último cierre (70)
        assert result.buy_and_hold_equity == 700
        assert result.buy_and_hold_return() == pytest.approx(-0.3)

    def test_measures_the_buy_and_hold_max_drawdown_when_the_strategy_never_operates(
        self,
    ) -> None:
        result = self._run({}, NO_FEES)

        # Benchmark: compra 10 unidades a 100 (apertura de la vela 1) y mantiene.
        # Cierres de las velas 1 a 5: 105, 115, 118, 95 y 70 (liquidación final).
        # Curva: 1000, 1050, 1150, 1180, 950, 700. Pico 1180 y caída hasta 700
        assert result.buy_and_hold_max_drawdown() == pytest.approx((1180 - 700) / 1180)
        # La estrategia no opera: su curva es plana y su caída es 0
        assert result.max_drawdown() == 0

    def test_measures_the_buy_and_hold_max_drawdown_with_the_position_fraction(
        self,
    ) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0,
            stop_loss_rate=None,
            position_fraction=0.5,
            trailing_atr=None,
            allow_short=False,
            funding_rate=0.0,
        )

        result = self._run({}, config)

        # Benchmark: invierte 500 a 100 (5 unidades); 500 quedan en caja.
        # Curva: 1000, 1025, 1075, 1090, 975, 850. Pico 1090 y caída hasta 850
        assert result.buy_and_hold_max_drawdown() == pytest.approx((1090 - 850) / 1090)

    def test_buy_and_hold_max_drawdown_ignores_the_stop_loss(self) -> None:
        result = self._run({1: Operation.BUY}, WITH_STOP, STOP_PRICES)

        # Benchmark sin stop: 10 unidades a 100. Cierres 102, 94 y 96 (liquidación).
        # Curva: 1000, 1020, 940, 960. Pico 1020 y caída hasta 940
        assert result.buy_and_hold_max_drawdown() == pytest.approx((1020 - 940) / 1020)
        # La estrategia sí sale por el stop en 95: su caída es (1020 - 950) / 1020
        assert result.max_drawdown() == pytest.approx((1020 - 950) / 1020)

    def test_the_strategy_only_sees_candles_up_to_the_current_one(self) -> None:
        strategy = ScriptedStrategy({})

        Backtester(strategy, NO_FEES).run(CandlesMother.from_open_close(PRICES))

        assert strategy.seen == [1, 2, 3, 4, 5]

    def test_fails_when_there_are_no_candles_left_to_execute_the_first_order(
        self,
    ) -> None:
        candles = CandlesMother.from_open_close(PRICES[:1])

        with pytest.raises(InsufficientCandles):
            Backtester(ScriptedStrategy({}), NO_FEES).run(candles)

    def test_buys_only_the_position_fraction_of_the_cash(self) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0,
            stop_loss_rate=None,
            position_fraction=0.5,
            trailing_atr=None,
            allow_short=False,
            funding_rate=0.0,
        )

        result = self._run({1: Operation.BUY, 3: Operation.SELL}, config)

        # Invierte 500 a 100 (5 unidades) y vende a 120: 600. La otra mitad no se toca
        assert_single_trade(
            result.trades,
            hour(1),
            hour(3),
            entry=100,
            exit_=120,
            return_rate=0.2,
            exit_reason=ExitReason.SIGNAL,
        )
        assert result.equity_curve == pytest.approx(
            (1000, 1025, 1075, 1100, 1100, 1100)
        )
        assert result.final_equity == pytest.approx(1100)
        assert result.total_return() == pytest.approx(0.1)

    @pytest.mark.parametrize("stop_loss_rate", [1, 1.2, -0.05])
    def test_rejects_a_stop_loss_rate_outside_zero_and_one_exclusive(
        self, stop_loss_rate: float
    ) -> None:
        with pytest.raises(ValueError):
            BacktestConfig(
                initial_cash=1000,
                fee_rate=0,
                stop_loss_rate=stop_loss_rate,
                position_fraction=1,
                trailing_atr=None,
                allow_short=False,
                funding_rate=0.0,
            )

    @pytest.mark.parametrize("position_fraction", [0, 1.1, -0.5])
    def test_rejects_a_position_fraction_outside_zero_exclusive_and_one(
        self, position_fraction: float
    ) -> None:
        with pytest.raises(ValueError):
            BacktestConfig(
                initial_cash=1000,
                fee_rate=0,
                stop_loss_rate=None,
                position_fraction=position_fraction,
                trailing_atr=None,
                allow_short=False,
                funding_rate=0.0,
            )

    def test_closes_at_the_stop_price_when_the_low_touches_it(self) -> None:
        result = self._run({1: Operation.BUY}, WITH_STOP, STOP_PRICES)

        # La vela 2 baja a 94: el mínimo toca el stop (95) y se cierra a 95, no a 94
        # Equity: 10 unidades a 102 = 1020 en la vela 1; 10 * 95 = 950 tras el stop
        assert_single_trade(
            result.trades,
            hour(1),
            hour(2),
            entry=100,
            exit_=95,
            return_rate=-0.05,
            exit_reason=ExitReason.STOP_LOSS,
        )
        assert result.equity_curve == pytest.approx((1000, 1020, 950, 950))
        assert result.final_equity == pytest.approx(950)

    def test_keeps_the_position_when_the_low_stays_above_the_stop(self) -> None:
        result = self._run({1: Operation.BUY, 3: Operation.SELL}, WITH_STOP)

        # Los mínimos de las velas 1 a 3 (100, 110, 118) no tocan el 95
        assert_single_trade(
            result.trades,
            hour(1),
            hour(3),
            entry=100,
            exit_=120,
            return_rate=0.2,
            exit_reason=ExitReason.SIGNAL,
        )
        assert result.final_equity == 1200

    def test_stops_out_on_the_low_even_when_the_candle_closes_above_the_stop(
        self,
    ) -> None:
        candles = CandlesMother.from_open_high_low_close(
            [
                (100, 100, 100, 100),
                (100, 102, 100, 102),
                # Mecha hasta 94, pero cierra en 98: el stop se evalúa con el mínimo
                (100, 100, 94, 98),
            ]
        )

        result = Backtester(ScriptedStrategy({1: Operation.BUY}), WITH_STOP).run(
            candles
        )

        assert_single_trade(
            result.trades,
            hour(1),
            hour(2),
            entry=100,
            exit_=95,
            return_rate=-0.05,
            exit_reason=ExitReason.STOP_LOSS,
        )
        assert result.equity_curve == pytest.approx((1000, 1020, 950))

    def test_closes_at_the_open_when_the_candle_gaps_below_the_stop(self) -> None:
        prices = [(100, 100), (100, 102), (90, 92)]

        result = self._run({1: Operation.BUY}, WITH_STOP, prices)

        # La vela 2 abre en 90, ya debajo del stop: se cierra a la apertura (90)
        assert_single_trade(
            result.trades,
            hour(1),
            hour(2),
            entry=100,
            exit_=90,
            return_rate=-0.1,
            exit_reason=ExitReason.STOP_LOSS,
        )
        assert result.equity_curve == pytest.approx((1000, 1020, 900))

    def test_stops_out_on_the_same_candle_it_buys_when_its_low_touches_the_stop(
        self,
    ) -> None:
        prices = [(100, 100), (100, 90)]

        result = self._run({1: Operation.BUY}, WITH_STOP, prices)

        # Compra a 100 en la vela 1 y su mínimo (90) toca el stop: sale a 95 ahí mismo
        assert_single_trade(
            result.trades,
            hour(1),
            hour(1),
            entry=100,
            exit_=95,
            return_rate=-0.05,
            exit_reason=ExitReason.STOP_LOSS,
        )
        assert result.equity_curve == pytest.approx((1000, 950))

    def test_does_not_buy_again_while_the_strategy_keeps_saying_buy_after_a_stop(
        self,
    ) -> None:
        prices = STOP_PRICES + [(96, 100)]
        orders = {
            1: Operation.BUY,
            2: Operation.BUY,
            3: Operation.BUY,
            4: Operation.BUY,
        }

        result = self._run(orders, WITH_STOP, prices)

        # Tras el stop en la vela 2, los BUY de las velas 3 y 4 se ignoran
        assert_single_trade(
            result.trades,
            hour(1),
            hour(2),
            entry=100,
            exit_=95,
            return_rate=-0.05,
            exit_reason=ExitReason.STOP_LOSS,
        )
        assert result.final_equity == pytest.approx(950)

    def test_buys_again_after_the_strategy_holds_following_a_stop(self) -> None:
        prices = STOP_PRICES + [(96, 100), (100, 104)]
        orders = {1: Operation.BUY, 2: Operation.BUY, 3: Operation.HOLD}
        orders.update({4: Operation.BUY, 5: Operation.SELL})

        result = self._run(orders, WITH_STOP, prices)

        # La vela 3 emite HOLD y desbloquea: la vela 4 compra a 96 con los 950 de caja
        # 950 / 96 unidades vendidas a 100 = 989,58: un 100 / 96 - 1 sobre lo invertido
        assert len(result.trades) == 2
        assert result.trades[0].exit_reason is ExitReason.STOP_LOSS
        trade = result.trades[1]
        assert (trade.entry_time, trade.exit_time) == (hour(4), hour(5))
        assert (trade.entry_price, trade.exit_price) == (96, 100)
        assert trade.return_rate == pytest.approx(100 / 96 - 1)
        assert trade.exit_reason is ExitReason.SIGNAL
        assert result.equity_curve == pytest.approx(
            (1000, 1020, 950, 950, 989.5833333, 989.5833333)
        )

    def test_a_sell_on_the_stop_candle_does_not_sell_twice(self) -> None:
        result = self._run(
            {1: Operation.BUY, 2: Operation.SELL}, WITH_STOP, STOP_PRICES[:3]
        )

        # El stop cierra en la vela 2 y su SELL se ignora: una sola operación
        assert_single_trade(
            result.trades,
            hour(1),
            hour(2),
            entry=100,
            exit_=95,
            return_rate=-0.05,
            exit_reason=ExitReason.STOP_LOSS,
        )
        assert result.equity_curve == pytest.approx((1000, 1020, 950))

    def test_a_sell_after_a_stop_releases_the_block(self) -> None:
        prices = STOP_PRICES + [(96, 100), (100, 104)]
        orders = {1: Operation.BUY, 2: Operation.BUY, 3: Operation.SELL}
        orders.update({4: Operation.BUY, 5: Operation.SELL})

        result = self._run(orders, WITH_STOP, prices)

        # La vela 3 vende (sin posición) y libera; la vela 4 compra a 96
        assert len(result.trades) == 2
        assert result.trades[0].exit_reason is ExitReason.STOP_LOSS
        trade = result.trades[1]
        assert (trade.entry_time, trade.exit_time) == (hour(4), hour(5))
        assert (trade.entry_price, trade.exit_price) == (96, 100)
        assert trade.return_rate == pytest.approx(100 / 96 - 1)
        assert trade.exit_reason is ExitReason.SIGNAL

    def test_a_hold_on_the_stop_candle_releases_the_block(self) -> None:
        prices = STOP_PRICES + [(96, 100)]
        orders = {1: Operation.BUY, 2: Operation.HOLD, 3: Operation.BUY}
        orders[4] = Operation.SELL

        result = self._run(orders, WITH_STOP, prices)

        # HOLD en la vela del stop cuenta para desbloquear: la vela 3 compra a 94
        assert len(result.trades) == 2
        assert result.trades[0].exit_reason is ExitReason.STOP_LOSS
        trade = result.trades[1]
        assert (trade.entry_time, trade.exit_time) == (hour(3), hour(4))
        assert (trade.entry_price, trade.exit_price) == (94, 96)
        assert trade.return_rate == pytest.approx(96 / 94 - 1)
        assert trade.exit_reason is ExitReason.SIGNAL

    def test_a_sell_on_the_stop_candle_releases_the_block(self) -> None:
        prices = STOP_PRICES + [(96, 100)]
        orders = {1: Operation.BUY, 2: Operation.SELL, 3: Operation.BUY}
        orders[4] = Operation.SELL

        result = self._run(orders, WITH_STOP, prices)

        # SELL en la vela del stop se ignora para ejecución, pero desbloquea
        assert len(result.trades) == 2
        assert result.trades[0].exit_reason is ExitReason.STOP_LOSS
        assert result.trades[1].entry_time == hour(3)
        assert result.trades[1].exit_reason is ExitReason.SIGNAL

    def test_applies_the_fee_to_the_stop_exit(self) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0.01,
            stop_loss_rate=0.05,
            position_fraction=1.0,
            trailing_atr=None,
            allow_short=False,
            funding_rate=0.0,
        )

        result = self._run({1: Operation.BUY}, config, STOP_PRICES[:3])

        # Compra 1000 * 0.99 / 100 = 9.9 unidades; sale a 95 y paga comisión:
        # 9.9 * 95 * 0.99 = 931.095 (-6,89 %)
        assert_single_trade(
            result.trades,
            hour(1),
            hour(2),
            entry=100,
            exit_=95,
            return_rate=-0.068905,
            exit_reason=ExitReason.STOP_LOSS,
        )
        assert result.final_equity == pytest.approx(931.095)
        assert result.equity_curve == pytest.approx((1000, 1009.8, 931.095))

    def test_stop_applies_to_the_position_fraction_only(self) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0,
            stop_loss_rate=0.05,
            position_fraction=0.5,
            trailing_atr=None,
            allow_short=False,
            funding_rate=0.0,
        )

        result = self._run({1: Operation.BUY}, config, STOP_PRICES[:3])

        # Invierte 500 a 100 (5 unidades); sale a 95 = 475 sobre 500 (-5 %)
        assert_single_trade(
            result.trades,
            hour(1),
            hour(2),
            entry=100,
            exit_=95,
            return_rate=-0.05,
            exit_reason=ExitReason.STOP_LOSS,
        )
        assert result.final_equity == pytest.approx(975)
        assert result.equity_curve == pytest.approx((1000, 1010, 975))

    def test_compares_against_buy_and_hold_without_stop_and_with_the_same_size(
        self,
    ) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0,
            stop_loss_rate=0.05,
            position_fraction=0.5,
            trailing_atr=None,
            allow_short=False,
            funding_rate=0.0,
        )

        result = self._run({}, config, STOP_PRICES)

        # El benchmark compra 500 a 100 (5 unidades), no se para en el 94 y acaba a 96:
        # 500 + 5 * 96 = 980. Con stop sería 975 y con toda la caja 960.
        assert result.buy_and_hold_equity == pytest.approx(980)
        assert result.final_equity == 1000

    def test_aligns_the_curve_times_with_both_equity_curves(self) -> None:
        result = self._run({1: Operation.BUY, 3: Operation.SELL}, NO_FEES)

        # Un instante por punto: desde la vela de la primera decisión hasta la última
        assert result.curve_times == tuple(hour(index) for index in range(6))
        assert len(result.curve_times) == len(result.equity_curve)
        assert len(result.curve_times) == len(result.buy_and_hold_curve)

    @staticmethod
    def _run(
        orders: dict[int, Operation],
        config: BacktestConfig,
        prices: list[tuple[float, float]] = PRICES,
    ):
        candles = CandlesMother.from_open_close(prices)
        return Backtester(ScriptedStrategy(orders), config).run(candles)
