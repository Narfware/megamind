from datetime import datetime

import pytest

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.backtest_result import BacktestResult
from megamind.application.backtesting.out_of_sample_backtest import (
    OutOfSampleBacktest,
)
from megamind.domain.candle import Candles
from megamind.domain.errors import SegmentTooShort
from megamind.domain.interfaces.strategy import Operation, Strategy, StrategyResult
from tests.application.scripted_strategy import ScriptedStrategy
from tests.domain.candles_mother import START, STEP, CandlesMother

# Apertura y cierre de cada vela. Con 0.6, las 6 primeras son entrenamiento y
# las 4 últimas prueba. Las órdenes se ejecutan a la apertura de la siguiente vela.
PRICES = [
    (100, 100),
    (100, 110),
    (110, 120),
    (120, 130),
    (130, 140),
    (140, 150),
    (150, 150),
    (125, 125),
    (125, 100),
    (100, 90),
]
NO_FEES = BacktestConfig(
    initial_cash=1000,
    fee_rate=0,
    stop_loss_rate=None,
    position_fraction=1.0,
    trailing_atr=None,
    allow_short=False,
    funding_rate=0.0,
)
# Compra en la apertura de la vela 1 y vende en la apertura de la vela 3
ORDERS = {1: Operation.BUY, 3: Operation.SELL}


class RecordingStrategy(Strategy):
    """Siempre HOLD. Anota la primera vela que recibe en cada decisión."""

    def __init__(self, min_candles: int) -> None:
        self._min_candles = min_candles
        self.first_seen: list[datetime] = []

    @property
    def min_candles(self) -> int:
        return self._min_candles

    def compute(self, candles: Candles) -> StrategyResult:
        self.first_seen.append(candles[0].timestamp)
        return StrategyResult(Operation.HOLD)


def hour(index: int) -> datetime:
    return START + STEP * index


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


class TestOutOfSampleBacktest:
    def test_the_test_segment_starts_right_after_the_train_segment(self) -> None:
        candles = CandlesMother.from_open_close(PRICES)

        result = OutOfSampleBacktest(ScriptedStrategy(ORDERS), NO_FEES).run(
            candles, train_fraction=0.6
        )

        assert result.train_candles.timestamps() == [hour(index) for index in range(6)]
        assert result.test_candles.timestamps() == [
            hour(index) for index in range(6, 10)
        ]

    def test_each_segment_trades_only_with_its_own_candles(self) -> None:
        candles = CandlesMother.from_open_close(PRICES)

        result = OutOfSampleBacktest(ScriptedStrategy(ORDERS), NO_FEES).run(
            candles, train_fraction=0.6
        )

        # Entrenamiento: compra a 100 (vela 1) y vende a 120 (vela 3): +20 %
        assert trade_summary(result.train) == [
            (hour(1), hour(3), 100, 120, 0.2, "signal"),
        ]
        # Equity: 10 unidades; 1100 y 1200 al cierre de las velas 1 y 2; luego 1200
        assert result.train.equity_curve == (1000, 1100, 1200, 1200, 1200, 1200)
        assert result.train.final_equity == 1200
        # Prueba: la misma orden, pero sobre sus velas. Compra a 125 (vela 7) y vende
        # a 100 (vela 9): -20 %. Con 8 unidades, 1000 a 125 y 800 a 100
        assert trade_summary(result.test) == [
            (hour(7), hour(9), 125, 100, -0.2, "signal"),
        ]
        assert result.test.equity_curve == (1000, 1000, 800, 800)
        assert result.test.final_equity == 800

    def test_each_segment_is_compared_with_its_own_buy_and_hold(self) -> None:
        candles = CandlesMother.from_open_close(PRICES)

        result = OutOfSampleBacktest(ScriptedStrategy(ORDERS), NO_FEES).run(
            candles, train_fraction=0.6
        )

        # Entrenamiento: 10 unidades a 100 y se liquidan a 150 = 1500 (+50 %)
        assert result.train.buy_and_hold_equity == 1500
        # Prueba: 8 unidades a 125 y se liquidan a 90 = 720 (-28 %). La serie entera
        # daría 900 (de 100 a 90) y no es lo que se compara aquí
        assert result.test.buy_and_hold_equity == 720

    def test_the_test_warm_up_only_sees_test_candles(self) -> None:
        strategy = RecordingStrategy(min_candles=3)
        candles = CandlesMother.from_open_close(PRICES)

        OutOfSampleBacktest(strategy, NO_FEES).run(candles, train_fraction=0.6)

        # Entrenamiento: las decisiones ven desde la vela 0. Prueba: la primera
        # decisión ve desde la vela 6, sin velas de entrenamiento para calentar
        assert strategy.first_seen == [hour(0), hour(0), hour(0), hour(6)]

    @pytest.mark.parametrize(
        ("min_candles", "segment", "received", "required"),
        [
            (5, "prueba", 4, 6),
            (7, "entrenamiento", 6, 8),
        ],
    )
    def test_names_the_segment_that_is_too_short_for_the_strategy(
        self, min_candles: int, segment: str, received: int, required: int
    ) -> None:
        candles = CandlesMother.from_open_close(PRICES)
        backtest = OutOfSampleBacktest(RecordingStrategy(min_candles), NO_FEES)

        with pytest.raises(SegmentTooShort) as error:
            backtest.run(candles, train_fraction=0.6)

        assert str(error.value) == (
            f"El tramo de {segment} tiene {received} velas "
            f"y necesita al menos {required}"
        )

    @pytest.mark.parametrize("train_fraction", [0, 1, -0.5, 1.5])
    def test_rejects_a_train_fraction_outside_zero_and_one_exclusive(
        self, train_fraction: float
    ) -> None:
        candles = CandlesMother.from_open_close(PRICES)
        backtest = OutOfSampleBacktest(ScriptedStrategy(ORDERS), NO_FEES)

        with pytest.raises(ValueError):
            backtest.run(candles, train_fraction=train_fraction)

    def test_rejects_a_fraction_that_leaves_a_segment_empty(self) -> None:
        # 0.01 de 10 velas deja el entrenamiento con 0 velas
        candles = CandlesMother.from_open_close(PRICES)
        backtest = OutOfSampleBacktest(ScriptedStrategy(ORDERS), NO_FEES)

        with pytest.raises(ValueError):
            backtest.run(candles, train_fraction=0.01)

    def test_moves_the_cut_when_the_train_fraction_changes(self) -> None:
        candles = CandlesMother.from_open_close(PRICES)

        result = OutOfSampleBacktest(ScriptedStrategy(ORDERS), NO_FEES).run(
            candles, train_fraction=0.8
        )

        # 8 velas de entrenamiento (0 a 7) y solo 2 de prueba (8 y 9)
        assert result.train_candles.timestamps() == [hour(index) for index in range(8)]
        assert result.test_candles.timestamps() == [hour(8), hour(9)]
