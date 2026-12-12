from datetime import datetime, timedelta

import pytest

from megamind.application.backtesting.backtest_result import BacktestResult
from megamind.application.backtesting.trade import ExitReason, Trade
from megamind.domain.side import Side

START = datetime(2024, 1, 1)
DAY = timedelta(days=1)
HOUR = timedelta(hours=1)


def daily(count: int) -> tuple[datetime, ...]:
    return tuple(START + DAY * index for index in range(count))


def hourly(count: int) -> tuple[datetime, ...]:
    return tuple(START + HOUR * index for index in range(count))


def result(
    equity_curve: tuple[float, ...],
    buy_and_hold_curve: tuple[float, ...],
    curve_times: tuple[datetime, ...],
    trades: tuple[Trade, ...],
) -> BacktestResult:
    return BacktestResult(
        initial_cash=equity_curve[0],
        final_equity=equity_curve[-1],
        buy_and_hold_equity=buy_and_hold_curve[-1],
        buy_and_hold_curve=buy_and_hold_curve,
        trades=trades,
        equity_curve=equity_curve,
        curve_times=curve_times,
    )


def trade(return_rate: float, fees: float) -> Trade:
    return Trade(
        side=Side.LONG,
        entry_time=START,
        exit_time=START + DAY,
        entry_price=100,
        exit_price=100 * (1 + return_rate),
        return_rate=return_rate,
        fees=fees,
        exit_reason=ExitReason.SIGNAL,
    )


class TestSharpeRatio:
    def test_annualizes_the_mean_over_the_deviation_with_the_daily_frequency(
        self,
    ) -> None:
        # Retornos 0,1 / -0,1 / 0,1: media 1/30, desviación muestral √(1/75),
        # media/desviación = 1/√12. Tres días, tres retornos: 365 por año, √365.
        curve = (100, 110, 99, 108.9)
        sut = result(curve, curve, daily(4), ())

        assert sut.sharpe_ratio() == pytest.approx((365 / 12) ** 0.5)

    def test_annualizes_with_the_real_duration_when_the_candles_are_hourly(
        self,
    ) -> None:
        # Mismos retornos en tres horas: 3 × 8760 / 3 = 8760 periodos por año
        curve = (100, 110, 99, 108.9)
        sut = result(curve, curve, hourly(4), ())

        assert sut.sharpe_ratio() == pytest.approx((8760 / 12) ** 0.5)

    def test_is_zero_when_the_equity_curve_is_flat(self) -> None:
        curve = (100, 100, 100, 100)
        sut = result(curve, curve, daily(4), ())

        assert sut.sharpe_ratio() == 0.0

    def test_is_unavailable_when_the_curve_has_a_single_return(self) -> None:
        curve = (100, 110)
        sut = result(curve, curve, daily(2), ())

        assert sut.sharpe_ratio() is None

    def test_computes_the_buy_and_hold_sharpe_on_the_benchmark_curve(self) -> None:
        flat = (100, 100, 100, 100)
        benchmark = (100, 110, 99, 108.9)
        sut = result(flat, benchmark, daily(4), ())

        assert sut.buy_and_hold_sharpe_ratio() == pytest.approx((365 / 12) ** 0.5)
        assert sut.sharpe_ratio() == 0.0


class TestSharpeStandardError:
    def test_is_one_over_the_square_root_of_the_years_of_the_curve(self) -> None:
        # Cuatro años de curva: 1 / √4
        curve = (100, 110)
        sut = result(curve, curve, (START, START + 4 * 365 * DAY), ())

        assert sut.sharpe_standard_error() == pytest.approx(0.5)


class TestTradeAverages:
    def test_averages_the_return_and_the_fees_over_the_closed_trades(self) -> None:
        curve = (100, 100)
        trades = (trade(0.10, fees=0.002), trade(-0.04, fees=0.004))
        sut = result(curve, curve, daily(2), trades)

        assert sut.average_return_per_trade() == pytest.approx(0.03)
        assert sut.average_fees_per_trade() == pytest.approx(0.003)

    def test_is_unavailable_when_there_are_no_trades(self) -> None:
        curve = (100, 100)
        sut = result(curve, curve, daily(2), ())

        assert sut.average_return_per_trade() is None
        assert sut.average_fees_per_trade() is None
