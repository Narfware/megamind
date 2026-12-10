"""Genera `regression_daily.csv`: 300 velas diarias sintéticas, con semilla fija.

Alterna régimenes de tendencia y de rango, con distinta volatilidad, para que las
estrategias tengan algo que hacer. Son datos de prueba: sirven para detectar cambios
en el motor, nunca para sacar conclusiones sobre una estrategia.

Reproducir (desde la raíz del repo):
    uv run python src/tests/data/generate_regression_candles.py
"""

import csv
import math
import random
from datetime import datetime, timedelta
from pathlib import Path

SEED = 20230101
START = datetime(2023, 1, 1)  # Naive, en UTC, como los datos descargados
START_PRICE = 30_000.0
OUTPUT = Path(__file__).with_name("regression_daily.csv")

# (días, deriva diaria del logaritmo del precio, volatilidad diaria)
REGIMES = [
    (60, 0.004, 0.020),  # subida suave
    (40, 0.000, 0.015),  # rango tranquilo
    (50, -0.006, 0.030),  # caída con volatilidad
    (30, 0.000, 0.020),  # rango
    (70, 0.005, 0.025),  # subida fuerte
    (50, -0.002, 0.040),  # caída volátil
]


def main() -> None:
    rng = random.Random(SEED)
    rows = [
        _row(index, candle) for index, candle in enumerate(_candles(rng, START_PRICE))
    ]
    with OUTPUT.open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["timestamp", "open", "high", "low", "close", "volume"])
        writer.writerows(rows)


def _candles(rng: random.Random, previous_close: float) -> list[tuple[float, ...]]:
    candles = []
    for days, drift, volatility in REGIMES:
        for _ in range(days):
            close = previous_close * math.exp(drift + volatility * rng.gauss(0, 1))
            open_ = previous_close * math.exp(0.002 * rng.gauss(0, 1))
            wick = volatility * 0.5
            high = max(open_, close) * (1 + wick * abs(rng.gauss(0, 1)))
            low = min(open_, close) * (1 - wick * abs(rng.gauss(0, 1)))
            volume = rng.lognormvariate(6, 0.5)
            candles.append((open_, high, low, close, volume))
            previous_close = close
    return candles


def _row(index: int, candle: tuple[float, ...]) -> list[str]:
    open_, high, low, close, volume = candle
    timestamp = START + timedelta(days=index)
    return [
        timestamp.isoformat(),
        f"{open_:.2f}",
        f"{high:.2f}",
        f"{low:.2f}",
        f"{close:.2f}",
        f"{volume:.3f}",
    ]


if __name__ == "__main__":
    main()
