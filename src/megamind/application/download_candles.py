from megamind.domain.candle import Candles
from megamind.domain.interfaces.candle_source import CandleSource
from megamind.domain.interfaces.candle_writer import CandleWriter


class DownloadCandles:
    """Carga un rango de velas de una fuente y lo guarda.

    Si la carga falla, no escribe nada.
    """

    def __init__(self, source: CandleSource, writer: CandleWriter) -> None:
        self._source = source
        self._writer = writer

    def run(self) -> Candles:
        candles = self._source.load()
        self._writer.write(candles)
        return candles
