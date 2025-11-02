import pandas as pd

from megamind.domain.candle import Candles
from megamind.domain.interfaces.ichimoku_calculator import (
    IchimokuCalculator,
    IchimokuResult,
)


class PandasIchimokuCalculator(IchimokuCalculator):
    TENKAN_PERIOD = 9
    KIJUN_PERIOD = 26
    SENKOU_B_PERIOD = 52
    DISPLACEMENT = 26

    def compute(self, candles: Candles) -> IchimokuResult:
        df = pd.DataFrame(
            {
                "timestamp": [c.timestamp for c in candles],
                "high": candles.highs(),
                "low": candles.lows(),
                "close": candles.closes(),
            }
        ).set_index("timestamp")

        tenkan = (
            df["high"].rolling(self.TENKAN_PERIOD).max()
            + df["low"].rolling(self.TENKAN_PERIOD).min()
        ) / 2

        kijun = (
            df["high"].rolling(self.KIJUN_PERIOD).max()
            + df["low"].rolling(self.KIJUN_PERIOD).min()
        ) / 2

        senkou_a = ((tenkan + kijun) / 2).shift(self.DISPLACEMENT)

        senkou_b = (
            (
                df["high"].rolling(self.SENKOU_B_PERIOD).max()
                + df["low"].rolling(self.SENKOU_B_PERIOD).min()
            )
            / 2
        ).shift(self.DISPLACEMENT)

        last_close = df["close"].iloc[-1]
        top = max(senkou_a.iloc[-1], senkou_b.iloc[-1])
        bottom = min(senkou_a.iloc[-1], senkou_b.iloc[-1])

        return IchimokuResult(
            is_close_above_cloud=last_close > top,
            is_close_under_cloud=last_close < bottom,
        )
