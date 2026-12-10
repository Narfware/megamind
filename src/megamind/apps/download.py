import argparse
import sys
from pathlib import Path

from megamind.application.download_candles import DownloadCandles
from megamind.apps.arguments import utc_day
from megamind.domain.errors import CandleGaps, ExchangeUnavailable, NoCandlesFound
from megamind.infrastructure.binance_candle_source import (
    INTERVAL_STEPS,
    BinanceCandleSource,
)
from megamind.infrastructure.csv_candle_writer import CsvCandleWriter

DOWNLOAD_ERRORS = (NoCandlesFound, CandleGaps, ExchangeUnavailable)


def main(argv: list[str]) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if args.start >= args.end:
        parser.error("--from debe ser anterior a --to")

    source = BinanceCandleSource(
        args.base_url, args.pair, args.timeframe, args.start, args.end
    )
    try:
        candles = DownloadCandles(source, CsvCandleWriter(args.out)).run()
    except DOWNLOAD_ERRORS as error:
        print(error, file=sys.stderr)
        return 1

    print(
        f"Guardadas {len(candles)} velas de {args.pair} {args.timeframe} en {args.out}"
    )
    return 0


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Descarga velas históricas públicas de Binance a un CSV"
    )
    parser.add_argument("--pair", default="BTCUSDT")
    parser.add_argument("--timeframe", required=True, choices=sorted(INTERVAL_STEPS))
    parser.add_argument(
        "--from", dest="start", type=utc_day, required=True, help="Incluido, UTC"
    )
    parser.add_argument(
        "--to", dest="end", type=utc_day, required=True, help="Excluido, UTC"
    )
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--base-url", default="https://api.binance.com")
    return parser


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
