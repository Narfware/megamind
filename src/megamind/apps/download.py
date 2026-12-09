import argparse
import sys
from datetime import datetime
from pathlib import Path

from megamind.application.download_candles import DownloadCandles
from megamind.domain.errors import CandleGaps, NoCandlesFound
from megamind.infrastructure.binance_candle_source import (
    INTERVAL_STEPS,
    BinanceCandleSource,
)
from megamind.infrastructure.csv_candle_writer import CsvCandleWriter


def main(argv: list[str]) -> int:
    args = _parser().parse_args(argv)
    source = BinanceCandleSource(
        args.base_url, args.pair, args.timeframe, args.start, args.end
    )
    try:
        candles = DownloadCandles(source, CsvCandleWriter(args.out)).run()
    except (NoCandlesFound, CandleGaps) as error:
        print(error, file=sys.stderr)
        return 1

    print(
        f"Guardadas {len(candles)} velas de {args.pair} {args.timeframe} en {args.out}"
    )
    return 0


def _day(text: str) -> datetime:
    return datetime.fromisoformat(text)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Descarga velas históricas públicas de Binance a un CSV"
    )
    parser.add_argument("--pair", default="BTCUSDT")
    parser.add_argument("--timeframe", required=True, choices=sorted(INTERVAL_STEPS))
    parser.add_argument(
        "--from", dest="start", type=_day, required=True, help="Incluido, AAAA-MM-DD"
    )
    parser.add_argument(
        "--to", dest="end", type=_day, required=True, help="Excluido, AAAA-MM-DD"
    )
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--base-url", default="https://api.binance.com")
    return parser


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
