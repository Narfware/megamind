import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime, timedelta

from megamind.domain.candle import Candle, Candles
from megamind.domain.errors import CandleGaps, NoCandlesFound
from megamind.domain.interfaces.candle_source import CandleSource

# Duración de cada vela por intervalo de Binance que usa el proyecto
INTERVAL_STEPS = {"1h": timedelta(hours=1), "4h": timedelta(hours=4)}
PAGE_LIMIT = 1000
UNKNOWN_SYMBOL_CODE = -1121


class BinanceCandleSource(CandleSource):
    """Histórico público de klines de Binance, sin claves.

    `start` es inclusivo y `end` exclusivo. Las fechas naive se interpretan en UTC.
    """

    def __init__(
        self,
        base_url: str,
        symbol: str,
        interval: str,
        start: datetime,
        end: datetime,
    ) -> None:
        self._base_url = base_url
        self._symbol = symbol
        self._interval = interval
        self._step = INTERVAL_STEPS[interval]
        self._start = start
        self._end = end

    def load(self) -> Candles:
        candles = Candles(self._candle(kline) for kline in self._all_klines())
        if len(candles) == 0:
            raise NoCandlesFound(
                f"Sin velas de {self._symbol} {self._interval} "
                f"entre {self._start.isoformat()} y {self._end.isoformat()}"
            )
        self._ensure_no_gaps(candles)
        return candles

    def _all_klines(self) -> list[list[object]]:
        klines: list[list[object]] = []
        end_ms = _to_millis(self._end) - 1
        cursor = _to_millis(self._start)
        while cursor <= end_ms:
            page = self._page(cursor, end_ms)
            if not page:
                break
            klines += page
            cursor = int(page[-1][0]) + 1
        return klines

    def _page(self, start_ms: int, end_ms: int) -> list[list[object]]:
        query = urllib.parse.urlencode(
            {
                "symbol": self._symbol,
                "interval": self._interval,
                "startTime": start_ms,
                "endTime": end_ms,
                "limit": PAGE_LIMIT,
            }
        )
        try:
            with urllib.request.urlopen(f"{self._base_url}/api/v3/klines?{query}") as r:
                return json.load(r)
        except urllib.error.HTTPError as error:
            if _is_unknown_symbol(error):
                raise NoCandlesFound(
                    f"El par {self._symbol} no existe en el exchange"
                ) from error
            raise

    @staticmethod
    def _candle(kline: list[object]) -> Candle:
        return Candle(
            timestamp=_from_millis(int(kline[0])),
            open=float(kline[1]),
            high=float(kline[2]),
            low=float(kline[3]),
            close=float(kline[4]),
            volume=float(kline[5]),
        )

    def _ensure_no_gaps(self, candles: Candles) -> None:
        timestamps = candles.timestamps()
        gaps = [
            (before, after)
            for before, after in zip(timestamps, timestamps[1:], strict=False)
            if after - before > self._step
        ]
        if not gaps:
            return
        raise CandleGaps(gaps)


def _is_unknown_symbol(error: urllib.error.HTTPError) -> bool:
    if error.code != 400:
        return False
    return json.loads(error.read()).get("code") == UNKNOWN_SYMBOL_CODE


def _to_millis(moment: datetime) -> int:
    return int(moment.replace(tzinfo=UTC).timestamp() * 1000)


def _from_millis(millis: int) -> datetime:
    return datetime.fromtimestamp(millis / 1000, tz=UTC).replace(tzinfo=None)
