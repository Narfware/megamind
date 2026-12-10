import math
from datetime import datetime, timedelta

import pytest

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.backtester import Backtester
from megamind.application.backtesting.yearly_returns import yearly_returns
from megamind.domain.candle import Candle, Candles
from megamind.domain.interfaces.strategy import Operation
from tests.application.scripted_strategy import ScriptedStrategy

NO_FEES = BacktestConfig(
    initial_cash=1000,
    fee_rate=0,
    stop_loss_rate=None,
    position_fraction=1.0,
    trailing_atr=None,
    allow_short=False,
    funding_rate=0.0,
)
# Una vela por día desde el 29/12/2023 hasta el 3/01/2024, como (apertura, cierre)
DAILY_START = datetime(2023, 12, 29)
DAILY_PRICES = [(100, 100), (100, 110), (110, 120), (120, 130), (130, 150), (150, 165)]
# Compra en la apertura del 30/12 (100) y vende en la apertura del 02/01 (130).
# La clave es len(velas vistas) = índice + 1: la orden se ejecuta en la vela siguiente.
ORDERS = {1: Operation.BUY, 4: Operation.SELL}


def daily_candles(
    prices: list[tuple[float, float]], start: datetime = DAILY_START
) -> Candles:
    return Candles(
        Candle(
            timestamp=start + timedelta(days=index),
            open=open_,
            high=max(open_, close),
            low=min(open_, close),
            close=close,
            volume=1000,
        )
        for index, (open_, close) in enumerate(prices)
    )


class TestYearlyReturns:
    def test_returns_each_year_when_the_run_crosses_new_year(self) -> None:
        # Velas (apertura, cierre): 29/12 100-100, 30/12 100-110, 31/12 110-120,
        # 01/01 120-130, 02/01 130-150, 03/01 150-165.
        # Estrategia (equity al cierre de cada vela): 1000, 1100, 1200, 1300 y, tras
        # vender a 130 en la apertura del 02/01, 1300 hasta el final.
        # Por año: 2023 cierra en 1200 -> 1200 / 1000 - 1 = +20 %;
        # 2024 cierra en 1300 -> 1300 / 1200 - 1 = 1/12 (+8,33 %).
        # Comprar y mantener: 1100, 1200, 1300, 1500, 1650. 2023 = +20 %;
        # 2024 = 1650 / 1200 - 1 = +37,5 %.
        candles = daily_candles(DAILY_PRICES)
        result = Backtester(ScriptedStrategy(ORDERS), NO_FEES).run(candles)

        returns = yearly_returns(candles, result)

        assert [r.year for r in returns] == [2023, 2024]
        assert [r.strategy_return for r in returns] == pytest.approx([0.2, 1 / 12])
        assert [r.buy_and_hold_return for r in returns] == pytest.approx([0.2, 0.375])

    def test_chains_to_the_total_return_of_the_run(self) -> None:
        candles = daily_candles(DAILY_PRICES)
        result = Backtester(ScriptedStrategy(ORDERS), NO_FEES).run(candles)

        returns = yearly_returns(candles, result)

        chained = math.prod(1 + r.strategy_return for r in returns) - 1
        assert chained == pytest.approx(result.total_return())
        assert result.total_return() == pytest.approx(0.3)

    def test_chains_buy_and_hold_to_its_total_return(self) -> None:
        candles = daily_candles(DAILY_PRICES)
        result = Backtester(ScriptedStrategy(ORDERS), NO_FEES).run(candles)

        returns = yearly_returns(candles, result)

        chained = math.prod(1 + r.buy_and_hold_return for r in returns) - 1
        assert chained == pytest.approx(result.buy_and_hold_return())
        assert result.buy_and_hold_return() == pytest.approx(0.65)

    def test_marks_only_the_first_and_last_year_as_partial(self) -> None:
        # Del 31/12/2023 al 2/01/2025 (369 días): 2023 parcial, 2024 completo,
        # 2025 parcial
        prices = [(100, 100)] * 369
        candles = daily_candles(prices, start=datetime(2023, 12, 31))
        result = Backtester(ScriptedStrategy({}), NO_FEES).run(candles)

        returns = yearly_returns(candles, result)

        assert [(r.year, r.partial) for r in returns] == [
            (2023, True),
            (2024, False),
            (2025, True),
        ]
