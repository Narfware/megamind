import argparse
import sys
from datetime import datetime
from pathlib import Path

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.backtest_result import BacktestResult
from megamind.application.backtesting.backtester import Backtester
from megamind.application.backtesting.out_of_sample_backtest import OutOfSampleBacktest
from megamind.application.backtesting.out_of_sample_result import OutOfSampleResult
from megamind.apps.arguments import utc_day
from megamind.apps.strategies import STRATEGIES
from megamind.domain.candle import Candles
from megamind.domain.errors import SegmentTooShort
from megamind.infrastructure.csv_candle_source import CsvCandleSource

# Un tramo demasiado corto, o un --split que deja un tramo vacío (ValueError)
SEGMENT_ERRORS = (SegmentTooShort, ValueError)


def main(argv: list[str]) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if _is_reversed(args.start, args.end):
        parser.error("--from debe ser anterior a --to")
    try:
        config = BacktestConfig(
            initial_cash=args.cash,
            fee_rate=args.fee,
            stop_loss_rate=args.stop_loss,
            position_fraction=args.position_size,
        )
    except ValueError as error:
        parser.error(str(error))
    candles = CsvCandleSource(args.csv).load().between(args.start, args.end)
    if args.split is None:
        return _print_backtests(args.strategy, candles, config)
    return _print_out_of_sample(args.strategy, candles, config, args.split)


def _print_backtests(names: list[str], candles: Candles, config: BacktestConfig) -> int:
    for name in names:
        result = Backtester(STRATEGIES[name](), config).run(candles)
        print(report(name, result))
    return 0


def _print_out_of_sample(
    names: list[str], candles: Candles, config: BacktestConfig, train_fraction: float
) -> int:
    try:
        reports = [
            out_of_sample_report(
                name,
                OutOfSampleBacktest(STRATEGIES[name](), config).run(
                    candles, train_fraction
                ),
            )
            for name in names
        ]
    except SEGMENT_ERRORS as error:
        print(error, file=sys.stderr)
        return 1
    print("\n".join(reports))
    return 0


def report(name: str, result: BacktestResult) -> str:
    return "\n".join([f"== {name} ==", *_metrics(result)])


def out_of_sample_report(name: str, result: OutOfSampleResult) -> str:
    return "\n".join(
        [
            f"== {name} ==",
            _segment_title("Entrenamiento", result.train_candles),
            *_metrics(result.train),
            "",
            _segment_title("Prueba", result.test_candles),
            *_metrics(result.test),
        ]
    )


def _metrics(result: BacktestResult) -> list[str]:
    return [
        f"Equity final:       {result.final_equity:,.2f}"
        f" (inicial {result.initial_cash:,.2f})",
        f"Rentabilidad:       {result.total_return():+.2%}",
        f"Comprar y mantener: {result.buy_and_hold_return():+.2%}",
        f"Máxima caída:       {result.max_drawdown():.2%}",
        f"Operaciones:        {result.number_of_trades()}",
        f"Aciertos:           {result.win_rate():.0%}",
    ]


def _segment_title(name: str, candles: Candles) -> str:
    first = candles[0].timestamp
    last = candles.last().timestamp
    count = f"{len(candles):,}".replace(",", ".")
    return f"{name} ({first:%Y-%m-%d} → {last:%Y-%m-%d}, {count} velas)"


def _is_reversed(start: datetime | None, end: datetime | None) -> bool:
    if start is None or end is None:
        return False
    return start >= end


def _train_fraction(text: str) -> float:
    try:
        fraction = float(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"{text!r} no es un número") from error
    if not 0 < fraction < 1:
        raise argparse.ArgumentTypeError(f"{text} debe estar en (0, 1)")
    return fraction


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Backtest de estrategias sobre un CSV")
    parser.add_argument("--csv", type=Path, required=True)
    parser.add_argument(
        "--strategy",
        nargs="+",
        choices=sorted(STRATEGIES),
        default=sorted(STRATEGIES),
        help="Una o varias estrategias; por defecto, todas",
    )
    parser.add_argument("--cash", type=float, default=10_000.0)
    parser.add_argument("--fee", type=float, default=0.001, help="Por operación")
    parser.add_argument(
        "--stop-loss", type=float, help="Cierre si cae este % desde la compra (0.05)"
    )
    parser.add_argument(
        "--position-size",
        type=float,
        default=1.0,
        help="Fracción de la caja que se invierte en cada compra (0.5 = la mitad)",
    )
    parser.add_argument(
        "--split",
        type=_train_fraction,
        help="Parte inicial para entrenar (0.7); el resto se usa como prueba",
    )
    parser.add_argument(
        "--from", dest="start", type=utc_day, help="Incluido, UTC (AAAA-MM-DD)"
    )
    parser.add_argument(
        "--to", dest="end", type=utc_day, help="Excluido, UTC (AAAA-MM-DD)"
    )
    return parser


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
