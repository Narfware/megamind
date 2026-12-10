from dataclasses import dataclass
from itertools import accumulate

from megamind.application.backtesting.trade import Trade
from megamind.domain.side import Side


@dataclass(frozen=True)
class BacktestResult:
    initial_cash: float
    final_equity: float
    buy_and_hold_equity: float
    buy_and_hold_curve: tuple[float, ...]
    trades: tuple[Trade, ...]
    equity_curve: tuple[float, ...]

    def total_return(self) -> float:
        return self.final_equity / self.initial_cash - 1

    def buy_and_hold_return(self) -> float:
        return self.buy_and_hold_equity / self.initial_cash - 1

    def number_of_trades(self) -> int:
        return len(self.trades)

    def number_of_trades_on(self, side: Side) -> int:
        return sum(trade.side is side for trade in self.trades)

    def win_rate(self) -> float:
        if not self.trades:
            return 0.0
        return sum(trade.is_winner() for trade in self.trades) / len(self.trades)

    def max_drawdown(self) -> float:
        return _max_drawdown(self.equity_curve)

    def buy_and_hold_max_drawdown(self) -> float:
        return _max_drawdown(self.buy_and_hold_curve)


def _max_drawdown(curve: tuple[float, ...]) -> float:
    peaks = accumulate(curve, max)
    return max((peak - value) / peak for peak, value in zip(peaks, curve, strict=True))
