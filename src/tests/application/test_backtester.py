from datetime import datetime

import pytest

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.backtester import Backtester
from megamind.application.backtesting.trade import ExitReason, Trade
from megamind.domain.candle import Candles
from megamind.domain.errors import InsufficientCandles
from megamind.domain.interfaces.strategy import Operation, Strategy, StrategyResult
from tests.domain.candles_mother import START, STEP, CandlesMother

# Apertura y cierre de cada vela. Las órdenes se ejecutan a la apertura.
PRICES = [(100, 100), (100, 105), (110, 115), (120, 118), (90, 95), (80, 70)]
NO_FEES = BacktestConfig(
    initial_cash=1000, fee_rate=0, stop_loss_rate=None, position_fraction=1.0
)


class ScriptedStrategy(Strategy):
    """Decide según cuántas velas ve; HOLD si no hay orden para ese momento."""

    def __init__(self, orders: dict[int, Operation]) -> None:
        self._orders = orders
        self.seen: list[int] = []

    @property
    def min_candles(self) -> int:
        return 1

    def compute(self, candles: Candles) -> StrategyResult:
        self.seen.append(len(candles))
        return StrategyResult(self._orders.get(len(candles), Operation.HOLD))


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
            initial_cash=1000, fee_rate=0.01, stop_loss_rate=None, position_fraction=1.0
        )

        result = self._run({1: Operation.BUY, 3: Operation.SELL}, config)

        # 1000 * 0.99 / 100 = 9.9 unidades; 9.9 * 120 * 0.99 = 1176.12
        assert result.final_equity == pytest.approx(1176.12)
        assert result.trades[0].return_rate == pytest.approx(0.17612)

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
            initial_cash=1000, fee_rate=0, stop_loss_rate=None, position_fraction=0.5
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
            )

    @staticmethod
    def _run(orders: dict[int, Operation], config: BacktestConfig):
        candles = CandlesMother.from_open_close(PRICES)
        return Backtester(ScriptedStrategy(orders), config).run(candles)
