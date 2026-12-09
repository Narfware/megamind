# megamind

Bot de trading en Python para **probar distintas estrategias y validarlas con backtesting** antes de operar con dinero. La primera estrategia es Ichimoku Kinko Hyo; la segunda, un cruce de medias móviles, demuestra que añadir otra no toca el resto.

Arquitectura modular, testable y desacoplada del broker y de las librerías: ver [docs/architecture.md](docs/architecture.md).

## Arrancar

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
pytest
```

## Backtest

Necesitas velas históricas en CSV (`timestamp,open,high,low,close,volume`, ISO 8601, orden cronológico):

```bash
PYTHONPATH=src python -m megamind.apps.backtest --csv datos/btc_1h.csv
PYTHONPATH=src python -m megamind.apps.backtest --csv datos/btc_1h.csv --strategy ichimoku --cash 10000 --fee 0.001
```

Sin `--strategy` se comparan todas sobre los mismos datos. La salida incluye la rentabilidad, la de comprar y mantener, la máxima caída, el número de operaciones y los aciertos. Los supuestos del simulador (ejecución a la apertura siguiente, comisiones, solo largos) están en [docs/backtesting.md](docs/backtesting.md): léelos antes de fiarte de un resultado.

## Comprobaciones

```bash
ruff check && ruff format --check && pytest
```

## Cómo trabajamos

Convenciones en [CLAUDE.md](CLAUDE.md) y `docs/`: [buenas prácticas](docs/good-practices.md), [testing](docs/testing.md), [arquitectura](docs/architecture.md). Con agentes: skills `slice-issues`, `implement-issues` y `pull-request` en `.claude/skills/`.
