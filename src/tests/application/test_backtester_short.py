import pytest

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.backtest_result import BacktestResult
from megamind.application.backtesting.backtester import Backtester
from megamind.application.backtesting.trade import ExitReason
from megamind.domain.interfaces.strategy import Operation
from megamind.domain.side import Side
from tests.application.scripted_strategy import ScriptedStrategy
from tests.domain.candles_mother import CandlesMother

SHORTS = BacktestConfig(
    initial_cash=1000,
    fee_rate=0,
    stop_loss_rate=None,
    position_fraction=1.0,
    trailing_atr=None,
    allow_short=True,
    funding_rate=0.0,
)


def run(
    orders: dict[int, Operation],
    prices: list[tuple[float, float]],
    config: BacktestConfig = SHORTS,
) -> BacktestResult:
    """Cada orden se ejecuta a la apertura de la vela cuya clave indica."""
    candles = CandlesMother.from_open_close(prices)
    return Backtester(ScriptedStrategy(orders), config).run(candles)


class TestShortPnl:
    def test_a_short_gains_when_the_price_falls(self) -> None:
        # Vende en corto a 100 (vela 1). El último cierre es 90 y cierra ahí
        result = run(
            {1: Operation.SELL},
            [(100, 100), (100, 100), (100, 90), (90, 90), (90, 90)],
        )

        # 10 unidades: gana 10 * (100 - 90) = 100 sobre 1000 de garantía
        [trade] = result.trades
        assert trade.side is Side.SHORT
        assert (trade.entry_price, trade.exit_price) == (100, 90)
        assert trade.return_rate == pytest.approx(0.1)
        assert trade.exit_reason is ExitReason.END_OF_DATA
        assert result.final_equity == pytest.approx(1100)
        assert result.equity_curve == pytest.approx((1000, 1000, 1100, 1100, 1100))

    def test_a_short_loses_when_the_price_rises(self) -> None:
        result = run(
            {1: Operation.SELL},
            [(100, 100), (100, 100), (100, 110), (110, 110), (110, 110)],
        )

        # 10 unidades: pierde 10 * (110 - 100) = 100 sobre la garantía
        [trade] = result.trades
        assert trade.return_rate == pytest.approx(-0.1)
        assert result.final_equity == pytest.approx(900)

    def test_a_flat_round_trip_pays_one_fee_on_each_side(self) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0.01,
            stop_loss_rate=None,
            position_fraction=1.0,
            trailing_atr=None,
            allow_short=True,
            funding_rate=0.0,
        )

        result = run({1: Operation.SELL}, [(100, 100)] * 4, config)

        # Entrada: garantía neta 990 y 9,9 unidades. Salida a 100: comisión de
        # 9,9 * 100 * 0.01 = 9,9. Caja: 990 - 9,9 = 980,10, un 1,99 % menos,
        # como un largo redondo
        assert result.final_equity == pytest.approx(980.1)
        assert result.trades[0].return_rate == pytest.approx(980.1 / 1000 - 1)


class TestSideChanges:
    def test_a_sell_with_a_long_open_closes_it_and_opens_a_short_at_the_same_open(
        self,
    ) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0.01,
            stop_loss_rate=None,
            position_fraction=1.0,
            trailing_atr=None,
            allow_short=True,
            funding_rate=0.0,
        )

        result = run(
            {1: Operation.BUY, 2: Operation.SELL},
            [(100, 100), (100, 100), (100, 100), (100, 100)],
            config,
        )

        # Compra a 100 con 9,9 unidades; a la apertura de la vela 2 las vende (980,10)
        # y con esa caja abre un corto (garantía 980,10, neta 970,30 con 9,70299
        # unidades). Al cerrar a 100 paga 9,70299 de comisión: 960,60.
        long_trade, short_trade = result.trades
        assert long_trade.side is Side.LONG
        assert long_trade.exit_reason is ExitReason.SIGNAL
        assert long_trade.return_rate == pytest.approx(980.1 / 1000 - 1)
        assert short_trade.side is Side.SHORT
        assert short_trade.exit_reason is ExitReason.END_OF_DATA
        assert short_trade.return_rate == pytest.approx(960.596 / 980.1 - 1)
        assert result.final_equity == pytest.approx(960.596)

    def test_a_buy_with_a_short_open_closes_it_and_opens_a_long_at_the_same_open(
        self,
    ) -> None:
        # Vende en corto a 100 (vela 1). A la apertura de la vela 3 (90) cierra el corto
        # con +100 y compra con los 1100 de caja: 1100 / 90 unidades
        result = run(
            {1: Operation.SELL, 3: Operation.BUY},
            [(100, 100), (100, 100), (100, 90), (90, 80)],
        )

        short_trade, long_trade = result.trades
        assert short_trade.side is Side.SHORT
        assert short_trade.exit_reason is ExitReason.SIGNAL
        assert (short_trade.entry_price, short_trade.exit_price) == (100, 90)
        assert short_trade.return_rate == pytest.approx(0.1)
        assert long_trade.side is Side.LONG
        assert (long_trade.entry_price, long_trade.exit_price) == (90, 80)
        # 1100 / 90 * 80 = 977,78: un -11,11 % sobre los 1100 con que entró
        assert long_trade.return_rate == pytest.approx(80 / 90 - 1)
        assert result.final_equity == pytest.approx(1100 / 90 * 80)

    def test_a_sell_with_no_cash_opens_a_short(self) -> None:
        result = run({1: Operation.SELL}, [(100, 100), (100, 100), (100, 100)])

        [trade] = result.trades
        assert trade.side is Side.SHORT
        assert trade.entry_price == 100

    def test_a_second_sell_while_short_is_ignored(self) -> None:
        result = run(
            {1: Operation.SELL, 2: Operation.SELL},
            [(100, 100), (100, 100), (100, 100), (100, 100)],
        )

        assert [trade.side for trade in result.trades] == [Side.SHORT]

    def test_a_sell_while_flat_does_nothing_without_allow_short(self) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0,
            stop_loss_rate=None,
            position_fraction=1.0,
            trailing_atr=None,
            allow_short=False,
            funding_rate=0.0,
        )

        result = run({1: Operation.SELL}, [(100, 100), (100, 100)], config)

        assert result.trades == ()
        assert result.final_equity == 1000


class TestShortPositionFraction:
    def test_a_short_only_reserves_the_position_fraction_as_collateral(self) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0,
            stop_loss_rate=None,
            position_fraction=0.5,
            trailing_atr=None,
            allow_short=True,
            funding_rate=0.0,
        )

        result = run(
            {1: Operation.SELL},
            [(100, 100), (100, 100), (100, 90), (90, 90)],
            config,
        )

        # Garantía 500 (5 unidades a 100); a 90 gana 50. Los 500 de caja no se tocan
        assert result.final_equity == pytest.approx(1050)
        assert result.trades[0].return_rate == pytest.approx(0.1)


class TestFunding:
    def test_a_short_pays_funding_at_the_open_of_each_candle_it_starts_open(
        self,
    ) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0,
            stop_loss_rate=None,
            position_fraction=1.0,
            trailing_atr=None,
            allow_short=True,
            funding_rate=0.01,
        )

        result = run({1: Operation.SELL}, [(100, 100)] * 4, config)

        # Abre en la vela 1 (10 unidades a 100). Las velas 2 y 3 empiezan con el corto
        # abierto: cada una paga 0,01 * 10 * 100 = 10. Al cerrar, 1000 - 20 = 980
        [trade] = result.trades
        assert trade.return_rate == pytest.approx(-0.02)
        assert result.final_equity == pytest.approx(980)
        assert result.equity_curve == pytest.approx((1000, 1000, 990, 980))

    def test_funding_comes_out_of_the_short_result_when_the_price_moves(self) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0,
            stop_loss_rate=None,
            position_fraction=1.0,
            trailing_atr=None,
            allow_short=True,
            funding_rate=0.01,
        )

        result = run(
            {1: Operation.SELL},
            [(100, 100), (100, 100), (100, 90), (90, 90)],
            config,
        )

        # Vela 2 (abre 100): paga 10. Vela 3 (abre 90): paga 0,01 * 10 * 90 = 9.
        # Ganancia 10 * (100 - 90) = 100. Caja: 1000 - 19 + 100 = 1081
        assert result.final_equity == pytest.approx(1081)
        assert result.trades[0].return_rate == pytest.approx(0.081)

    def test_a_long_pays_no_funding(self) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0,
            stop_loss_rate=None,
            position_fraction=1.0,
            trailing_atr=None,
            allow_short=True,
            funding_rate=0.01,
        )

        result = run({1: Operation.BUY}, [(100, 100)] * 4, config)

        assert result.final_equity == pytest.approx(1000)
