from datetime import datetime, timedelta
from megamind.domain.candle import Candle, Candles


class CandlesMother:
    @staticmethod
    def closes_above_cloud() -> Candles:
        timestamp = datetime.now()
        prices = list(range(100, 160))

        candles = Candles()
        for price in prices:
            candles.append(
                Candle(
                    timestamp=timestamp,
                    open=price - 2,
                    high=price + 2,
                    low=price - 3,
                    close=price,
                    volume=1000,
                )
            )
            timestamp += timedelta(hours=1)
        return candles

    @staticmethod
    def closes_under_cloud() -> Candles:
        timestamp = datetime.now()
        prices = list(range(160, 100, -1))

        candles = Candles()
        for price in prices:
            candles.append(
                Candle(
                    timestamp=timestamp,
                    open=price + 2,
                    high=price + 3,
                    low=price - 2,
                    close=price,
                    volume=1000,
                )
            )
            timestamp += timedelta(hours=1)
        return candles

    @staticmethod
    def closes_inside_cloud() -> Candles:
        timestamp = datetime.now()
        prices = [106 + ((-0.5) if i % 2 == 0 else 0.5) for i in range(60)]

        candles = Candles()
        for price in prices:
            candles.append(
                Candle(
                    timestamp=timestamp,
                    open=price - 0.5,
                    high=price + 0.5,
                    low=price - 1,
                    close=price,
                    volume=1000,
                )
            )
            timestamp += timedelta(hours=1)

        return candles
