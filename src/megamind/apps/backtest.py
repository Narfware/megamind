import argparse
import sys
from pathlib import Path

from megamind.application.backtesting.backtest_config import BacktestConfig
from megamind.application.backtesting.backtest_result import BacktestResult
from megamind.application.backtesting.backtester import Backtester
from megamind.apps.strategies import STRATEGIES
from megamind.infrastructure.csv_candle_source import CsvCandleSource


def main(argv: list[str]) -> int:
    args = _parser().parse_args(argv)
    candles = CsvCandleSource(args.csv).load()
    config = BacktestConfig(initial_cash=args.cash, fee_rate=args.fee)

    for name in args.strategy:
        result = Backtester(STRATEGIES[name](), config).run(candles)
        print(report(name, result))
    return 0


def report(name: str, result: BacktestResult) -> str:
    return "\n".join(
        [
            f"== {name} ==",
            f"Equity final:       {result.final_equity:,.2f}"
            f" (inicial {result.initial_cash:,.2f})",
            f"Rentabilidad:       {result.total_return():+.2%}",
            f"Comprar y mantener: {result.buy_and_hold_return():+.2%}",
            f"Máxima caída:       {result.max_drawdown():.2%}",
            f"Operaciones:        {result.number_of_trades()}",
            f"Aciertos:           {result.win_rate():.0%}",
        ]
    )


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
    return parser


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
