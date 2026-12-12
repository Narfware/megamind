from collections.abc import Callable

from megamind.domain.interfaces.strategy import Strategy
from megamind.domain.strategies.donchian_breakout import DonchianBreakoutStrategy
from megamind.domain.strategies.ichimoku import IchimokuStrategy
from megamind.domain.strategies.price_above_sma import PriceAboveSmaStrategy
from megamind.domain.strategies.rsi import RsiStrategy
from megamind.domain.strategies.sma_cross import SmaCrossStrategy
from megamind.domain.strategies.trend_vote import TrendVoteStrategy
from megamind.infrastructure.calculators.pandas_ichimoku_calculator import (
    PandasIchimokuCalculator,
)

STRATEGIES: dict[str, Callable[[], Strategy]] = {
    "ichimoku": lambda: IchimokuStrategy(calculator=PandasIchimokuCalculator()),
    "sma-cross": lambda: SmaCrossStrategy(fast_period=10, slow_period=30),
    "rsi": lambda: RsiStrategy(period=14, oversold=30, overbought=70),
    "donchian": lambda: DonchianBreakoutStrategy(entry_window=20, exit_window=10),
    "sma-100": lambda: PriceAboveSmaStrategy(period=100),
    "trend-vote-fast": lambda: TrendVoteStrategy(horizons=(10, 30, 60, 120)),
    "trend-vote": lambda: TrendVoteStrategy(horizons=(20, 50, 100, 200)),
    "trend-vote-slow": lambda: TrendVoteStrategy(horizons=(30, 75, 150, 300)),
}
