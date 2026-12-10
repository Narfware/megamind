import json
import urllib.error
import urllib.parse
import urllib.request
from datetime import UTC, datetime, timedelta

from megamind.domain.candle import Candle, Candles
from megamind.domain.errors import CandleGaps, ExchangeUnavailable, NoCandlesFound
from megamind.domain.interfaces.candle_source import CandleSource

# Duración de cada vela por intervalo de Binance que usa el proyecto
INTERVAL_STEPS = {
    "1h": timedelta(hours=1),
    "4h": timedelta(hours=4),
    "1d": timedelta(days=1),
}
PAGE_LIMIT = 1000
TIMEOUT_SECONDS = 30
UNKNOWN_SYMBOL_CODE = -1121
EPOCH = datetime(1970, 1, 1)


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
        page = self._page_from(_to_millis(self._start))
        while page:
            klines += page
            page = self._page_from(int(page[-1][0]) + 1)
        return klines

    def _page_from(self, cursor_ms: int) -> list[list[object]]:
        if cursor_ms > _to_millis(self._end) - 1:
            return []
        return self._page(cursor_ms)

    def _page(self, start_ms: int) -> list[list[object]]:
        try:
            return self._get_json(self._url(start_ms))
        except urllib.error.HTTPError as error:
            raise self._translate_http_error(error) from error
        except (urllib.error.URLError, TimeoutError) as error:
            raise ExchangeUnavailable(
                f"No se pudo conectar con el exchange: {error}"
            ) from error

    @staticmethod
    def _get_json(url: str) -> list[list[object]]:
        with urllib.request.urlopen(url, timeout=TIMEOUT_SECONDS) as response:
            return json.load(response)

    def _url(self, start_ms: int) -> str:
        query = urllib.parse.urlencode(
            {
                "symbol": self._symbol,
                "interval": self._interval,
                "startTime": start_ms,
                "endTime": _to_millis(self._end) - 1,
                "limit": PAGE_LIMIT,
            }
        )
        return f"{self._base_url}/api/v3/klines?{query}"

    def _translate_http_error(self, error: urllib.error.HTTPError) -> Exception:
        if _binance_code(error) == UNKNOWN_SYMBOL_CODE:
            return NoCandlesFound(f"El par {self._symbol} no existe en el exchange")
        return ExchangeUnavailable(f"El exchange respondió HTTP {error.code}")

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
        gaps = self._start_gap(timestamps[0]) + self._inner_gaps(timestamps)
        if not gaps:
            return
        raise CandleGaps(gaps)

    def _start_gap(self, first: datetime) -> list[tuple[datetime, datetime]]:
        # Solo se mira el borde inicial. El final no: la última vela puede estar
        # todavía formándose, y `end` puede caer en el futuro.
        expected = _first_aligned_at_or_after(self._start, self._step)
        if first <= expected:
            return []
        return [(expected, first)]

    def _inner_gaps(
        self, timestamps: list[datetime]
    ) -> list[tuple[datetime, datetime]]:
        return [
            (before, after)
            for before, after in zip(timestamps, timestamps[1:], strict=False)
            if after - before > self._step
        ]


def _binance_code(error: urllib.error.HTTPError) -> object:
    if error.code != 400:
        return None
    try:
        body = json.loads(error.read())
    except ValueError:
        return None
    return body.get("code") if isinstance(body, dict) else None


def _first_aligned_at_or_after(moment: datetime, step: timedelta) -> datetime:
    remainder = (moment - EPOCH) % step
    if remainder == timedelta(0):
        return moment
    return moment + (step - remainder)


def _to_millis(moment: datetime) -> int:
    return int(moment.replace(tzinfo=UTC).timestamp() * 1000)


def _from_millis(millis: int) -> datetime:
    return datetime.fromtimestamp(millis / 1000, tz=UTC).replace(tzinfo=None)
