import pytest

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.backtest_result import BacktestResult
from megamind.application.backtesting.backtester import Backtester
from megamind.application.backtesting.trade import ExitReason
from megamind.application.backtesting.trailing_atr import TrailingAtr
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


FLAT = (100, 100, 100, 100)


def run_ohlc(
    orders: dict[int, Operation],
    candles: list[tuple[float, float, float, float]],
    config: BacktestConfig = SHORTS,
) -> BacktestResult:
    """Como `run`, con velas de apertura, máximo, mínimo y cierre explícitos."""
    return Backtester(ScriptedStrategy(orders), config).run(
        CandlesMother.from_open_high_low_close(candles)
    )


class TestLiquidation:
    def test_a_short_is_liquidated_when_the_high_reaches_twice_the_entry(self) -> None:
        # Entra a 100 con 1000 de garantía (10 unidades). Liquidación en 100 + 1000/10
        # = 200. La vela 2 llega a 205: se cierra a 200 y se pierde toda la garantía
        result = run_ohlc({1: Operation.SELL}, [FLAT, FLAT, (100, 205, 99, 102)])

        [trade] = result.trades
        assert trade.exit_reason is ExitReason.LIQUIDATION
        assert trade.exit_price == pytest.approx(200)
        assert trade.return_rate == pytest.approx(-1)
        assert result.final_equity == 0
        assert result.equity_curve == pytest.approx((1000, 1000, 0))

    def test_a_short_liquidated_on_its_entry_candle_closes_at_the_liquidation_price(
        self,
    ) -> None:
        # Entra a la apertura de la vela 1 (100) con 10 unidades. Esa misma vela sube a
        # 205: la liquidación (200) ya se toca al abrir, así que sale allí y no en la
        # vela siguiente
        result = run_ohlc({1: Operation.SELL}, [FLAT, (100, 205, 99, 102), FLAT])

        [trade] = result.trades
        assert trade.exit_reason is ExitReason.LIQUIDATION
        assert (trade.entry_price, trade.exit_price) == pytest.approx((100, 200))
        assert trade.return_rate == pytest.approx(-1)
        assert result.final_equity == 0
        assert result.equity_curve == pytest.approx((1000, 0, 0))

    def test_a_gap_above_the_liquidation_price_closes_at_the_open(self) -> None:
        result = run_ohlc({1: Operation.SELL}, [FLAT, FLAT, (210, 215, 205, 212)])

        # Abre en 210, ya por encima de 200: se cierra a 210. La pérdida de 1100 no
        # puede pasar de la garantía: el capital queda en 0, no en -100
        [trade] = result.trades
        assert trade.exit_reason is ExitReason.LIQUIDATION
        assert trade.exit_price == pytest.approx(210)
        assert result.final_equity == 0

    def test_a_liquidation_keeps_the_cash_that_was_not_reserved(self) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0,
            stop_loss_rate=None,
            position_fraction=0.5,
            trailing_atr=None,
            allow_short=True,
            funding_rate=0.0,
        )

        result = run_ohlc(
            {1: Operation.SELL}, [FLAT, FLAT, (100, 205, 99, 102)], config
        )

        # Garantía 500 (5 unidades): liquidación en 200. Se pierde la garantía y los
        # 500 que no se reservaron siguen en caja
        assert result.trades[0].exit_reason is ExitReason.LIQUIDATION
        assert result.final_equity == pytest.approx(500)

    def test_a_rise_that_stops_below_the_liquidation_price_keeps_the_short(
        self,
    ) -> None:
        result = run_ohlc({1: Operation.SELL}, [FLAT, FLAT, (100, 199, 99, 199)])

        # Máximo 199 < 200: no liquida. Al final cierra a 199: 1000 - 10 * 99 = 10
        [trade] = result.trades
        assert trade.exit_reason is ExitReason.END_OF_DATA
        assert result.final_equity == pytest.approx(10)

    def test_funding_moves_the_liquidation_price_down(self) -> None:
        # Con 0,01 de financiación, la vela 2 cobra 10 (0,01 * 10 * 100) de la garantía:
        # la garantía restante es 990 y la liquidación baja a 100 + 990/10 = 199.
        # El máximo de la vela 2 (199) la alcanza
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0,
            stop_loss_rate=None,
            position_fraction=1.0,
            trailing_atr=None,
            allow_short=True,
            funding_rate=0.01,
        )

        result = run_ohlc(
            {1: Operation.SELL}, [FLAT, FLAT, (100, 199, 99, 199)], config
        )

        assert result.trades[0].exit_reason is ExitReason.LIQUIDATION
        assert result.trades[0].exit_price == pytest.approx(199)
        assert result.final_equity == 0

    def test_a_fixed_stop_below_the_liquidation_price_closes_first(self) -> None:
        config = BacktestConfig(
            initial_cash=1000,
            fee_rate=0,
            stop_loss_rate=0.05,
            position_fraction=1.0,
            trailing_atr=None,
            allow_short=True,
            funding_rate=0.0,
        )

        result = run_ohlc(
            {1: Operation.SELL}, [FLAT, FLAT, (100, 210, 99, 102)], config
        )

        # El stop (105) salta antes que la liquidación (200): sale a 105 con -50
        [trade] = result.trades
        assert trade.exit_reason is ExitReason.STOP_LOSS
        assert trade.exit_price == pytest.approx(105)
        assert result.final_equity == pytest.approx(950)


def short_config(
    stop_loss_rate: float | None = None,
    trailing_atr: TrailingAtr | None = None,
) -> BacktestConfig:
    return BacktestConfig(
        initial_cash=1000,
        fee_rate=0,
        stop_loss_rate=stop_loss_rate,
        position_fraction=1.0,
        trailing_atr=trailing_atr,
        allow_short=True,
        funding_rate=0.0,
    )


class TestShortFixedStop:
    def test_a_short_stops_out_when_the_high_reaches_the_stop_above_the_entry(
        self,
    ) -> None:
        # Entrada 100 con un 5 %: stop en 105. La vela 2 llega a 106
        result = run_ohlc(
            {1: Operation.SELL},
            [FLAT, FLAT, (100, 106, 99, 101)],
            short_config(stop_loss_rate=0.05),
        )

        [trade] = result.trades
        assert trade.exit_reason is ExitReason.STOP_LOSS
        assert trade.exit_price == pytest.approx(105)
        # 10 unidades: pierde 10 * 5 = 50 sobre la garantía
        assert trade.return_rate == pytest.approx(-0.05)
        assert result.final_equity == pytest.approx(950)

    def test_a_wick_above_the_stop_stops_out_even_when_the_candle_closes_below(
        self,
    ) -> None:
        result = run_ohlc(
            {1: Operation.SELL},
            [FLAT, FLAT, (100, 106, 97, 98)],
            short_config(stop_loss_rate=0.05),
        )

        # La mecha llega a 106 y cierra en 98: el stop se evalúa con el máximo
        assert result.trades[0].exit_reason is ExitReason.STOP_LOSS
        assert result.trades[0].exit_price == pytest.approx(105)

    def test_a_gap_above_the_stop_closes_at_the_open(self) -> None:
        result = run_ohlc(
            {1: Operation.SELL},
            [FLAT, FLAT, (108, 110, 107, 109)],
            short_config(stop_loss_rate=0.05),
        )

        # Abre en 108, ya por encima del stop: se cierra a 108, con -80
        assert result.trades[0].exit_price == pytest.approx(108)
        assert result.final_equity == pytest.approx(920)

    def test_a_high_that_stays_below_the_stop_keeps_the_short(self) -> None:
        result = run_ohlc(
            {1: Operation.SELL},
            [FLAT, FLAT, (100, 104, 99, 104)],
            short_config(stop_loss_rate=0.05),
        )

        # El máximo (104) no llega a 105: sigue abierto hasta el final, a 104
        [trade] = result.trades
        assert trade.exit_reason is ExitReason.END_OF_DATA
        assert result.final_equity == pytest.approx(960)

    def test_a_buy_on_the_stop_candle_is_ignored(self) -> None:
        result = run_ohlc(
            {1: Operation.SELL, 2: Operation.BUY},
            [FLAT, FLAT, (100, 106, 99, 101)],
            short_config(stop_loss_rate=0.05),
        )

        # El stop cierra en la vela 2 y su BUY se ignora: no abre un largo
        assert [trade.side for trade in result.trades] == [Side.SHORT]
        assert result.final_equity == pytest.approx(950)


class TestShortTrailingStop:
    def test_the_trailing_stop_follows_the_lowest_low_and_only_comes_closer(
        self,
    ) -> None:
        # Periodo 1: el ATR de cada vela es su rango verdadero (con el cierre anterior).
        # Vela 1: ATR 4. Vela 2: ATR 5. Vela 3: ATR 4.
        # Entrada a la apertura de la vela 2 (100) con el ATR de la vela 1 (4):
        # stop inicial 100 + 2 * 4 = 108. Mínimo de la vela 2: 97.
        # Vela 3 (decide con ATR 5): 97 + 2 * 5 = 107, baja el stop. Mínimo: 96.
        # Vela 4 (decide con ATR 4): 96 + 2 * 4 = 104, baja otra vez. Su máximo (105)
        # toca 104: sale a 104, no al máximo ni al mínimo de la vela
        prices = [
            (100, 101, 99, 100),
            (100, 103, 99, 102),
            (100, 101, 97, 98),
            (98, 100, 96, 99),
            (96, 105, 95, 100),
        ]
        config = short_config(trailing_atr=TrailingAtr(multiplier=2, period=1))

        result = run_ohlc({2: Operation.SELL}, prices, config)

        [trade] = result.trades
        assert trade.side is Side.SHORT
        assert trade.exit_reason is ExitReason.TRAILING_STOP
        assert trade.exit_price == pytest.approx(104)
        assert trade.return_rate == pytest.approx(-0.04)
        assert result.final_equity == pytest.approx(960)

    def test_the_trailing_stop_of_a_short_never_moves_up_after_a_rebound(self) -> None:
        # Mismo inicio que el caso anterior: stop 108 en la entrada, 107 y 104 después
        # (con mínimos 97 y 96). Vela 4 (ATR 4, mínimo 95): stop 103.
        # Vela 5: el ATR de la vela 4 es 4 y la vela 5 baja el mínimo a 90, pero su
        # rango (10) hace subir el candidato a 110. No sube: sigue en 103
        # Vela 6 llega a 104: sale a 103
        prices = [
            (100, 101, 99, 100),
            (100, 103, 99, 102),
            (100, 101, 97, 98),
            (98, 100, 96, 99),
            (96, 98, 95, 97),
            (97, 100, 90, 92),
            (92, 104, 91, 95),
        ]
        config = short_config(trailing_atr=TrailingAtr(multiplier=2, period=1))

        result = run_ohlc({2: Operation.SELL}, prices, config)

        [trade] = result.trades
        assert trade.exit_reason is ExitReason.TRAILING_STOP
        assert trade.exit_price == pytest.approx(103)
        assert result.final_equity == pytest.approx(970)

    def test_a_short_has_no_stop_while_the_atr_is_not_available(self) -> None:
        # Periodo 3: el primer ATR llega en la vela de decisión 3, así que las
        # decisiones 0 a 2 no tienen stop. El corto entra a 100 en la vela 1. La vela 2
        # sube a 150 y ningún stop la cierra (con cualquier stop de unos pocos % habría
        # saltado). El ATR de la vela 4 es (21 + 42 + 21) / 3 = 28, y el stop queda en
        # 99 + 2 * 28 = 155: la vela 4 llega a 130 y no lo toca
        result = run_ohlc(
            {1: Operation.SELL},
            [
                (100, 101, 99, 100),
                (100, 120, 99, 110),
                (110, 150, 108, 140),
                (140, 141, 120, 125),
                (125, 130, 118, 120),
            ],
            short_config(trailing_atr=TrailingAtr(multiplier=2, period=3)),
        )

        [trade] = result.trades
        assert trade.exit_reason is ExitReason.END_OF_DATA
        assert trade.exit_price == pytest.approx(120)
        assert result.final_equity == pytest.approx(800)
        assert result.equity_curve == pytest.approx((1000, 900, 600, 750, 800))


class TestReentryAfterAShortExit:
    def test_does_not_sell_again_while_the_strategy_keeps_saying_sell_after_a_stop(
        self,
    ) -> None:
        # El stop (105) cierra el corto en la vela 2. El SELL de la vela 3 se ignora
        result = run_ohlc(
            {1: Operation.SELL, 2: Operation.SELL, 3: Operation.SELL},
            [FLAT, FLAT, (100, 106, 97, 101), FLAT],
            short_config(stop_loss_rate=0.05),
        )

        assert len(result.trades) == 1
        assert result.final_equity == pytest.approx(950)

    def test_a_hold_unblocks_the_short_side_so_the_next_sell_opens_a_short(
        self,
    ) -> None:
        result = run_ohlc(
            {
                1: Operation.SELL,
                2: Operation.SELL,
                3: Operation.HOLD,
                4: Operation.SELL,
            },
            [FLAT, FLAT, (100, 106, 97, 101), FLAT, FLAT],
            short_config(stop_loss_rate=0.05),
        )

        # Tras el HOLD, el SELL de la vela 4 abre otro corto a 100 con los 950
        assert [trade.side for trade in result.trades] == [Side.SHORT, Side.SHORT]
        assert result.trades[1].entry_price == 100
        assert result.final_equity == pytest.approx(950)

    def test_a_buy_unblocks_the_short_side_and_opens_a_long(self) -> None:
        result = run_ohlc(
            {1: Operation.SELL, 2: Operation.SELL, 3: Operation.BUY},
            [FLAT, FLAT, (100, 106, 97, 101), FLAT, FLAT],
            short_config(stop_loss_rate=0.05),
        )

        # La señal contraria se ejecuta normalmente: BUY abre un largo a 100
        assert [trade.side for trade in result.trades] == [Side.SHORT, Side.LONG]
        assert result.final_equity == pytest.approx(950)

    def test_a_liquidation_blocks_the_short_side_too(self) -> None:
        result = run_ohlc(
            {1: Operation.SELL, 2: Operation.SELL, 3: Operation.SELL},
            [FLAT, FLAT, (100, 205, 99, 102), FLAT],
            short_config(),
        )

        assert [trade.exit_reason for trade in result.trades] == [
            ExitReason.LIQUIDATION
        ]
        assert result.final_equity == 0

    def test_a_buy_with_no_cash_left_after_a_liquidation_opens_nothing(self) -> None:
        # Tras la liquidación no queda caja: el BUY de la vela 4 no puede abrir un
        # largo de tamaño 0 (que daría una operación sin capital)
        result = run_ohlc(
            {1: Operation.SELL, 2: Operation.SELL, 4: Operation.BUY},
            [FLAT, FLAT, (100, 205, 99, 102), FLAT, FLAT],
            short_config(),
        )

        assert len(result.trades) == 1
        assert result.final_equity == 0


class TestSideChangeWithFunding:
    def test_a_buy_charges_funding_before_closing_a_short_and_opens_a_long(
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

        # Vende en corto a 100 (vela 1): 10 unidades. La vela 2 abre a 90 con el corto
        # abierto y paga 0,01 * 10 * 90 = 9. La vela 3 abre a 80: antes de que el BUY
        # cierre el corto, paga 0,01 * 10 * 80 = 8. Caja del corto al cerrar a 80:
        # 1000 - 17 + 10 * (100 - 80) = 1183. Con esos 1183 compra a 80 (14,7875
        # unidades) y la vela 4 cierra a 100: 14,7875 * 100 = 1478,75
        result = run(
            {1: Operation.SELL, 3: Operation.BUY},
            [(100, 100), (100, 100), (90, 90), (80, 80), (100, 100)],
            config,
        )

        short_trade, long_trade = result.trades
        assert short_trade.side is Side.SHORT
        assert short_trade.exit_reason is ExitReason.SIGNAL
        assert (short_trade.entry_price, short_trade.exit_price) == pytest.approx(
            (100, 80)
        )
        assert short_trade.return_rate == pytest.approx(0.183)
        assert long_trade.side is Side.LONG
        assert long_trade.exit_reason is ExitReason.END_OF_DATA
        assert (long_trade.entry_price, long_trade.exit_price) == pytest.approx(
            (80, 100)
        )
        assert long_trade.return_rate == pytest.approx(0.25)
        assert result.final_equity == pytest.approx(1478.75)
        assert result.equity_curve == pytest.approx((1000, 1000, 1091, 1183, 1478.75))
