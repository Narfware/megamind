from dataclasses import dataclass
from itertools import accumulate

from megamind.application.backtesting.trade import Trade


@dataclass(frozen=True)
class BacktestResult:
    initial_cash: float
    final_equity: float
    buy_and_hold_equity: float
    trades: tuple[Trade, ...]
    equity_curve: tuple[float, ...]

    def total_return(self) -> float:
        return self.final_equity / self.initial_cash - 1

    def buy_and_hold_return(self) -> float:
        return self.buy_and_hold_equity / self.initial_cash - 1

    def number_of_trades(self) -> int:
        return len(self.trades)

    def win_rate(self) -> float:
        if not self.trades:
            return 0.0
        return sum(trade.is_winner() for trade in self.trades) / len(self.trades)

    def max_drawdown(self) -> float:
        peaks = accumulate(self.equity_curve, max)
        return max(
            (peak - value) / peak
            for peak, value in zip(peaks, self.equity_curve, strict=True)
        )
