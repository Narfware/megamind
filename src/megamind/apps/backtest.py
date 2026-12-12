import argparse
import sys
from datetime import datetime
from pathlib import Path

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.backtest_result import BacktestResult
from megamind.application.backtesting.backtester import Backtester
from megamind.application.backtesting.out_of_sample_backtest import OutOfSampleBacktest
from megamind.application.backtesting.out_of_sample_result import OutOfSampleResult
from megamind.application.backtesting.trailing_atr import TrailingAtr
from megamind.application.backtesting.yearly_returns import YearlyReturn, yearly_returns
from megamind.apps.arguments import utc_day
from megamind.apps.strategies import STRATEGIES
from megamind.domain.candle import Candles
from megamind.domain.errors import SegmentTooShort
from megamind.domain.interfaces.strategy import Strategy
from megamind.domain.side import Side
from megamind.domain.strategies.regime_filtered import RegimeFilteredStrategy
from megamind.infrastructure.csv_candle_source import CsvCandleSource

# Un tramo demasiado corto, o un --split que deja un tramo vacío (ValueError)
SEGMENT_ERRORS = (SegmentTooShort, ValueError)
DEFAULT_ADX_PERIOD = 14
DEFAULT_ATR_PERIOD = 14
# Fecha de corte del proyecto: las velas con apertura desde aquí están reservadas
# y no se usan salvo --include-reserved (ver docs/backtesting.md).
RESERVED_FROM = datetime(2026, 12, 1)


def main(argv: list[str]) -> int:
    parser = _parser()
    args = parser.parse_args(argv)
    if args.adx_period is not None and args.adx_min is None:
        parser.error("--adx-period requiere --adx-min")
    if args.atr_period is not None and args.trailing_atr is None:
        parser.error("--atr-period requiere --trailing-atr")
    if _is_reversed(args.start, args.end):
        parser.error("--from debe ser anterior a --to")
    if _starts_in_reserved(args.start) and not args.include_reserved:
        parser.error(
            f"--from {args.start:%Y-%m-%d} cae en datos reservados (desde "
            f"{RESERVED_FROM:%Y-%m-%d}): usa --include-reserved para incluirlos"
        )
    if args.by_year and args.split is not None:
        parser.error("--by-year no se combina con --split")
    if args.funding_rate is not None and not args.short:
        parser.error("--funding-rate requiere --short")
    try:
        config = BacktestConfig(
            initial_cash=args.cash,
            fee_rate=args.fee,
            stop_loss_rate=args.stop_loss,
            position_fraction=args.position_size,
            trailing_atr=_trailing_atr(args),
            allow_short=args.short,
            funding_rate=_funding_rate(args),
        )
    except ValueError as error:
        parser.error(str(error))
    chosen = [_labeled(name, args) for name in args.strategy]
    usable = _usable_candles(CsvCandleSource(args.csv).load(), args.include_reserved)
    candles = usable.between(args.start, args.end)
    if args.include_reserved:
        print(_included_reserved_line(candles))
    if args.split is None:
        return _print_backtests(chosen, candles, config, args.by_year)
    return _print_out_of_sample(chosen, candles, config, args.split)


def _labeled(name: str, args: argparse.Namespace) -> tuple[str, Strategy]:
    if args.adx_min is None:
        return name, STRATEGIES[name]()
    filtered = RegimeFilteredStrategy(
        STRATEGIES[name](), _adx_period(args), args.adx_min
    )
    return f"{name} + adx>={args.adx_min:g}", filtered


def _print_backtests(
    chosen: list[tuple[str, Strategy]],
    candles: Candles,
    config: BacktestConfig,
    by_year: bool,
) -> int:
    for name, strategy in chosen:
        result = Backtester(strategy, config).run(candles)
        print(report(name, result, config.allow_short))
        if by_year:
            print("\n".join(_yearly_lines(yearly_returns(candles, result))))
    return 0


def _yearly_lines(rows: tuple[YearlyReturn, ...]) -> list[str]:
    lines = [
        "",
        "Por año (UTC, una sola ejecución)",
        f"{'Año':<16}{'Estrategia':>12}{'Comprar y mantener':>20}",
    ]
    for row in rows:
        lines.append(
            f"{_year_label(row):<16}{row.strategy_return:>+12.2%}"
            f"{row.buy_and_hold_return:>+20.2%}"
        )
    return lines


def _year_label(row: YearlyReturn) -> str:
    if row.partial:
        return f"{row.year} (parcial)"
    return str(row.year)


def _print_out_of_sample(
    chosen: list[tuple[str, Strategy]],
    candles: Candles,
    config: BacktestConfig,
    train_fraction: float,
) -> int:
    try:
        reports = [
            out_of_sample_report(
                name,
                OutOfSampleBacktest(strategy, config).run(candles, train_fraction),
                config.allow_short,
            )
            for name, strategy in chosen
        ]
    except SEGMENT_ERRORS as error:
        print(error, file=sys.stderr)
        return 1
    print("\n".join(reports))
    return 0


def report(name: str, result: BacktestResult, with_sides: bool) -> str:
    return "\n".join([f"== {name} ==", *_metrics(result, with_sides)])


def out_of_sample_report(name: str, result: OutOfSampleResult, with_sides: bool) -> str:
    return "\n".join(
        [
            f"== {name} ==",
            _segment_title("Entrenamiento", result.train_candles),
            *_metrics(result.train, with_sides),
            "",
            _segment_title("Prueba", result.test_candles),
            *_metrics(result.test, with_sides),
        ]
    )


def _metrics(result: BacktestResult, with_sides: bool) -> list[str]:
    return [
        f"Equity final:       {result.final_equity:,.2f}"
        f" (inicial {result.initial_cash:,.2f})",
        f"Rentabilidad:       {result.total_return():+.2%}",
        f"Comprar y mantener: {result.buy_and_hold_return():+.2%}",
        f"Máxima caída:       {result.max_drawdown():.2%}",
        f"Máxima caída (comprar y mantener): {result.buy_and_hold_max_drawdown():.2%}",
        _operations_line(result, with_sides),
        f"Aciertos:           {result.win_rate():.0%}",
        f"{'Sharpe:':<20}{_sharpe_text(result.sharpe_ratio(), result)}",
        "Sharpe (comprar y mantener): "
        f"{_sharpe_text(result.buy_and_hold_sharpe_ratio(), result)}",
        f"Media por operación: {_percent_text(result.average_return_per_trade(), '+')}",
        "Coste medio por operación: "
        f"{_percent_text(result.average_fees_per_trade(), '')}",
    ]


def _sharpe_text(sharpe: float | None, result: BacktestResult) -> str:
    if sharpe is None:
        return "no disponible"
    return f"{sharpe:.2f} (error estándar ≈ {result.sharpe_standard_error():.2f})"


def _percent_text(value: float | None, sign: str) -> str:
    if value is None:
        return "no disponible"
    return f"{value:{sign}.2%}"


def _operations_line(result: BacktestResult, with_sides: bool) -> str:
    if not with_sides:
        return f"Operaciones:        {result.number_of_trades()}"
    total = result.number_of_trades()
    longs = result.number_of_trades_on(Side.LONG)
    shorts = result.number_of_trades_on(Side.SHORT)
    return f"Operaciones:        {total} ({longs} largas, {shorts} cortas)"


def _segment_title(name: str, candles: Candles) -> str:
    first = candles[0].timestamp
    last = candles.last().timestamp
    count = f"{len(candles):,}".replace(",", ".")
    return f"{name} ({first:%Y-%m-%d} → {last:%Y-%m-%d}, {count} velas)"


def _is_reversed(start: datetime | None, end: datetime | None) -> bool:
    if start is None or end is None:
        return False
    return start >= end


def _starts_in_reserved(start: datetime | None) -> bool:
    if start is None:
        return False
    return start >= RESERVED_FROM


def _usable_candles(candles: Candles, include_reserved: bool) -> Candles:
    if include_reserved:
        return candles
    usable = candles.between(None, RESERVED_FROM)
    _warn_discarded(len(candles) - len(usable))
    return usable


def _warn_discarded(count: int) -> None:
    if count == 0:
        return
    print(
        "Aviso: datos reservados descartados (apertura desde "
        f"{RESERVED_FROM:%Y-%m-%d}): {_velas(count)}. "
        "Usa --include-reserved para incluirlos",
        file=sys.stderr,
    )


def _included_reserved_line(candles: Candles) -> str:
    reserved = len(candles.between(RESERVED_FROM, None))
    return (
        f"Incluye datos reservados (apertura desde {RESERVED_FROM:%Y-%m-%d}): "
        f"{_velas(reserved)}"
    )


def _velas(count: int) -> str:
    if count == 1:
        return "1 vela"
    return f"{count} velas"


def _trailing_atr(args: argparse.Namespace) -> TrailingAtr | None:
    if args.trailing_atr is None:
        return None
    return TrailingAtr(multiplier=args.trailing_atr, period=_atr_period(args))


def _funding_rate(args: argparse.Namespace) -> float:
    if args.funding_rate is None:
        return 0.0
    return args.funding_rate


def _adx_period(args: argparse.Namespace) -> int:
    if args.adx_period is None:
        return DEFAULT_ADX_PERIOD
    return args.adx_period


def _atr_period(args: argparse.Namespace) -> int:
    if args.atr_period is None:
        return DEFAULT_ATR_PERIOD
    return args.atr_period


def _train_fraction(text: str) -> float:
    try:
        fraction = float(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"{text!r} no es un número") from error
    if not 0 < fraction < 1:
        raise argparse.ArgumentTypeError(f"{text} debe estar en (0, 1)")
    return fraction


def _positive_float(text: str) -> float:
    try:
        number = float(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"{text!r} no es un número") from error
    if number <= 0:
        raise argparse.ArgumentTypeError(f"{text} debe ser positivo")
    return number


def _positive_int(text: str) -> int:
    try:
        number = int(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"{text!r} no es un entero") from error
    if number <= 0:
        raise argparse.ArgumentTypeError(f"{text} debe ser positivo")
    return number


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
        "--stop-loss", type=float, help="Cierre si cae este %% desde la compra (0.05)"
    )
    parser.add_argument(
        "--position-size",
        type=float,
        default=1.0,
        help="Fracción de la caja que se invierte en cada compra (0.5 = la mitad)",
    )
    parser.add_argument(
        "--trailing-atr",
        type=float,
        help="Stop que sigue al máximo a este múltiplo del ATR (3); no con --stop-loss",
    )
    parser.add_argument(
        "--atr-period",
        type=int,
        help="Periodo del ATR (con --trailing-atr; 14 por defecto)",
    )
    parser.add_argument(
        "--short",
        action="store_true",
        help="Permite posiciones cortas: SELL abre un corto y BUY lo cierra",
    )
    parser.add_argument(
        "--funding-rate",
        type=float,
        help="Financiación por vela con un corto abierto, sobre su valor (con --short)",
    )
    parser.add_argument(
        "--by-year",
        action="store_true",
        help="Añade una tabla con la rentabilidad de cada año natural (no con --split)",
    )
    parser.add_argument(
        "--split",
        type=_train_fraction,
        help="Parte inicial para entrenar (0.7); el resto se usa como prueba",
    )
    parser.add_argument(
        "--adx-min",
        type=_positive_float,
        help="Bloquea las compras si el ADX queda por debajo de este valor (25)",
    )
    parser.add_argument(
        "--adx-period",
        type=_positive_int,
        help="Periodo del ADX para --adx-min (14 por defecto)",
    )
    parser.add_argument(
        "--include-reserved",
        action="store_true",
        help=f"Incluye las velas reservadas (apertura desde {RESERVED_FROM:%Y-%m-%d})",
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
