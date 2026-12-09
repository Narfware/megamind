from dataclasses import dataclass


@dataclass(frozen=True)
class BacktestConfig:
    initial_cash: float
    fee_rate: float
