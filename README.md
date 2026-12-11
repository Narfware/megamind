# megamind

Bot de trading en Python para **probar distintas estrategias y validarlas con backtesting** antes de operar con dinero. La primera estrategia es Ichimoku Kinko Hyo; la segunda, un cruce de medias móviles, demuestra que añadir otra no toca el resto.

Arquitectura modular, testable y desacoplada del broker y de las librerías: ver [docs/architecture.md](docs/architecture.md).

## Arrancar

Requiere [uv](https://docs.astral.sh/uv/).

```bash
uv sync
uv run pytest
```

## Descargar histórico

Baja velas públicas de Binance (sin claves) a un CSV que lee el backtest. `--to` no se incluye; si el rango tiene huecos, no escribe el fichero:

```bash
uv run python -m megamind.apps.download --timeframe 1h --from 2023-01-01 --to 2024-01-01 --out datos/btc_1h.csv
```

## Backtest

Necesitas velas históricas en CSV (`timestamp,open,high,low,close,volume`, ISO 8601, orden cronológico):

```bash
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv --strategy ichimoku --cash 10000 --fee 0.001
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv --split 0.7
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv --adx-min 25
```

Sin `--strategy` se comparan todas sobre los mismos datos. La salida incluye la rentabilidad, la de comprar y mantener, la máxima caída, el número de operaciones y los aciertos. Los supuestos del simulador (ejecución a la apertura siguiente, comisiones, solo largos) están en [docs/backtesting.md](docs/backtesting.md): léelos antes de fiarte de un resultado.

Qué hace cada familia de estrategias y qué evidencia hay (con lo que no se pudo verificar): [docs/investigacion-estrategias.md](docs/investigacion-estrategias.md).

## Comprobaciones

```bash
uv run ruff check && uv run ruff format --check && uv run pytest
```

## Cómo trabajamos

Convenciones en [CLAUDE.md](CLAUDE.md) y `docs/`: [buenas prácticas](docs/good-practices.md), [testing](docs/testing.md), [arquitectura](docs/architecture.md). Con agentes: skills `slice-issues`, `implement-issues` y `pull-request` en `.claude/skills/`.
