from datetime import datetime, timedelta

from megamind.domain.candle import Candle, Candles

START = datetime(2024, 1, 1)
STEP = timedelta(hours=1)


class CandlesMother:
    @staticmethod
    def closes_above_cloud() -> Candles:
        return CandlesMother._around(closes=[float(p) for p in range(100, 200)])

    @staticmethod
    def closes_under_cloud() -> Candles:
        return CandlesMother._around(closes=[float(p) for p in range(200, 100, -1)])

    @staticmethod
    def closes_inside_cloud() -> Candles:
        # Sube 50 velas y se queda oscilando dentro de la nube que dejó la subida
        ramp = [100.0 + i for i in range(50)]
        plateau = [136 + (-0.5 if i % 2 == 0 else 0.5) for i in range(50)]
        return CandlesMother._around(closes=ramp + plateau)

    @staticmethod
    def rising(count: int) -> Candles:
        return CandlesMother._around(closes=[100.0 + i for i in range(count)])

    @staticmethod
    def falling(count: int) -> Candles:
        return CandlesMother._around(closes=[100.0 + count - i for i in range(count)])

    @staticmethod
    def flat(count: int) -> Candles:
        return CandlesMother._around(closes=[100.0] * count)

    @staticmethod
    def sideways(count: int) -> Candles:
        # Sube y baja un punto alternativamente: sin tendencia, sube y baja lo mismo
        return CandlesMother._around(
            closes=[100.0 if i % 2 == 0 else 101.0 for i in range(count)]
        )

    @staticmethod
    def two_swings() -> Candles:
        """40 velas: 15 planas, una subida y caída, 15 planas y otra subida y caída.

        Con `rsi` (15 velas de calentamiento) y sin comisiones, el benchmark compra
        a 100 en la vela 15 y mantiene hasta el final. Las caídas de cada tramo están
        calculadas en test_backtest_cli y test_backtest_split_cli.
        """
        flat = [(100, 100)] * 15
        first_swing = [(100, 120), (100, 90), (100, 110), (100, 80), (100, 105)]
        second_swing = [(100, 110), (100, 88), (100, 99), (100, 77), (100, 95)]
        return CandlesMother.from_open_close(flat + first_swing + flat + second_swing)

    @staticmethod
    def sustained_fall(count: int) -> Candles:
        """Cae 1 punto por vela, sin rebotes."""
        return CandlesMother._chained([300.0 - index for index in range(count)])

    @staticmethod
    def sustained_rise(count: int) -> Candles:
        """Sube 1 punto por vela, sin retrocesos."""
        return CandlesMother._chained([100.0 + index for index in range(count)])

    @staticmethod
    def sideways_range(count: int) -> Candles:
        """Oscila entre 100 y 110 en ciclos de 20 velas (sube 10 y baja 10)."""
        return CandlesMother._chained(
            [100.0 + 10 - abs(index % 20 - 10) for index in range(count)]
        )

    @staticmethod
    def from_open_close(prices: list[tuple[float, float]]) -> Candles:
        """Velas con la apertura y el cierre dados. Máximo y mínimo salen de ellos."""
        return Candles(
            Candle(
                timestamp=START + STEP * index,
                open=open_,
                high=max(open_, close),
                low=min(open_, close),
                close=close,
                volume=1000,
            )
            for index, (open_, close) in enumerate(prices)
        )

    @staticmethod
    def from_open_high_low_close(
        prices: list[tuple[float, float, float, float]],
    ) -> Candles:
        """Velas con apertura, máximo, mínimo y cierre dados, para velas con mecha."""
        return Candles(
            Candle(
                timestamp=START + STEP * index,
                open=open_,
                high=high,
                low=low,
                close=close,
                volume=1000,
            )
            for index, (open_, high, low, close) in enumerate(prices)
        )

    @staticmethod
    def _chained(closes: list[float]) -> Candles:
        """Cada vela abre donde cerró la anterior y su mecha no sobresale del cuerpo.

        Así un máximo o mínimo de vela solo lo marca el propio cierre o la apertura,
        sin que una mecha fija (como en `_around`) decida una ruptura.
        """
        opens = [closes[0], *closes[:-1]]
        return CandlesMother.from_open_close(list(zip(opens, closes, strict=True)))

    @staticmethod
    def _around(closes: list[float]) -> Candles:
        return Candles(
            Candle(
                timestamp=START + STEP * index,
                open=close - 0.5,
                high=close + 2,
                low=close - 3,
                close=close,
                volume=1000,
            )
            for index, close in enumerate(closes)
        )
