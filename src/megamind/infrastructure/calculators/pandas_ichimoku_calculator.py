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

    @property
    def min_candles(self) -> int:
        # La nube de hoy es la calculada hace DISPLACEMENT velas: hasta entonces
        # Senkou B es NaN y las comparaciones darían HOLD en silencio.
        return self.SENKOU_B_PERIOD + self.DISPLACEMENT

    def compute(self, candles: Candles) -> IchimokuResult:
        candles.require(self.min_candles)
        df = pd.DataFrame(
            {
                "timestamp": candles.timestamps(),
                "high": candles.highs(),
                "low": candles.lows(),
                "close": candles.closes(),
            }
        ).set_index("timestamp")

        tenkan = self._midpoint(df, self.TENKAN_PERIOD)
        kijun = self._midpoint(df, self.KIJUN_PERIOD)
        senkou_a = ((tenkan + kijun) / 2).shift(self.DISPLACEMENT)
        senkou_b = self._midpoint(df, self.SENKOU_B_PERIOD).shift(self.DISPLACEMENT)

        last_close = df["close"].iloc[-1]
        top = max(senkou_a.iloc[-1], senkou_b.iloc[-1])
        bottom = min(senkou_a.iloc[-1], senkou_b.iloc[-1])

        return IchimokuResult(
            is_close_above_cloud=bool(last_close > top),
            is_close_under_cloud=bool(last_close < bottom),
        )

    @staticmethod
    def _midpoint(df: pd.DataFrame, period: int) -> pd.Series:
        highest = df["high"].rolling(period).max()
        lowest = df["low"].rolling(period).min()
        return (highest + lowest) / 2
