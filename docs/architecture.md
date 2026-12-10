# Arquitectura

Un solo paquete Python con el dominio aislado de las librerías y de cualquier broker. El objetivo es poder **cambiar de estrategia, de fuente de datos o de broker sin tocar el resto**, y probar todo con datos históricos simulados.

## Estructura

```
src/
├── megamind/
│   ├── domain/                 # Negocio puro. Solo librería estándar
│   │   ├── candle.py           # Candle y Candles (colección de primera clase)
│   │   ├── errors.py           # Errores de dominio (InsufficientCandles...)
│   │   ├── portfolio.py        # Caja y posición, con comisiones
│   │   ├── interfaces/         # Puertos: Strategy, IchimokuCalculator, CandleSource, CandleWriter
│   │   ├── indicators/         # Cálculos puros en Python (ADX), sin pandas ni numpy
│   │   └── strategies/         # Una estrategia por fichero; RegimeFilteredStrategy envuelve a otra
│   ├── application/            # Casos de uso que orquestan el dominio
│   │   ├── download_candles.py # DownloadCandles: carga un rango de una fuente y lo guarda
│   │   └── backtesting/        # Backtester, OutOfSampleBacktest, BacktestConfig, BacktestResult, Trade
│   ├── infrastructure/         # Adaptadores: pandas, CSV, Binance (histórico público)
│   └── apps/                   # Puntos de entrada (CLI) y composición de dependencias
└── tests/                      # Espejo de src/megamind
```

## Reglas de dependencia

| Desde | No puede importar | Por qué |
| --- | --- | --- |
| `domain/` | `pandas`, `numpy`, `application`, `infrastructure`, `apps` | El dominio no conoce librerías ni IO |
| `application/` | `pandas`, `numpy`, `infrastructure`, `apps` | Los casos de uso hablan con puertos, no con adaptadores |
| `infrastructure/` | `apps` | Los adaptadores no saben quién los compone |

- ruff prohíbe `pandas`/`numpy` fuera de `infrastructure` (`TID251`) y los imports relativos (`TID252`), y `src/tests/test_architecture.py` comprueba qué capa importa a cuál. CI ejecuta las dos cosas: un import que rompe las fronteras no se mergea.
- Solo `apps/` conoce las clases concretas y las conecta. Es la raíz de composición.

## Puertos y adaptadores

- Un **puerto** es una clase abstracta en `domain/interfaces/` con el lenguaje del negocio (`Strategy`, `CandleSource`). El **adaptador** vive en `infrastructure/` (`PandasIchimokuCalculator`, `CsvCandleSource`).
- Se inyecta por constructor. Nunca se instancia un adaptador desde el dominio.

## Cómo añadir una estrategia

1. Test primero en `src/tests/domain/strategies/test_<nombre>_strategy.py`, con velas construidas por `CandlesMother`.
2. `domain/strategies/<nombre>.py` implementa `Strategy`: `min_candles` (velas necesarias) y `compute(candles) -> StrategyResult`. Devuelve `BUY`, `SELL` o `HOLD`, sin efectos secundarios.
3. Si necesita pandas u otra librería, define un puerto en `domain/interfaces/` y el adaptador en `infrastructure/`. Si es aritmética simple, queda en el dominio.
4. Regístrala en `apps/strategies.py` para poder lanzarla por nombre desde el CLI de backtesting.

Una estrategia **solo ve las velas que le pasan** (hasta la vela actual): no mira el futuro. El backtester lo garantiza dándole `candles.up_to(i)`.

## Cómo añadir un broker (cuando toque)

Puerto `Broker` en `domain/interfaces/` (`buy`, `sell`, `balance`), adaptador por exchange en `infrastructure/brokers/`, y un `PaperBroker` para operar en simulado con precios reales. El backtester no usa el puerto `Broker`: simula con `Portfolio`. YAGNI hasta tener el primer exchange.

## Pendiente para cuando haga falta

| Qué | Cuándo | Cómo |
| --- | --- | --- |
| Puerto `Broker` y `PaperBroker` | Al operar en simulado | Ver arriba |
| Take profit | Cuando una estrategia lo necesite en backtesting | Reglas en `domain/` junto al stop loss, no dentro de cada estrategia |
| Apalancamiento y short en broker real | Al operar en real, o si una estrategia pide más de 1x | Corto a 1x ya está en el backtest (`--short`); apalancamiento y margen de mantenimiento se añaden en `Position` con su test |
| Optimización de parámetros | Con 3+ estrategias comparables | Caso de uso en `application/` |

## Decisiones descartadas

| Opción | Por qué no |
| --- | --- |
| Backtester vectorizado con pandas | Es más rápido pero acopla la estrategia a pandas y facilita mirar al futuro sin querer. Se vuelve a valorar si el histórico crece mucho |
| Una interfaz por clase de dominio | YAGNI: solo hay puerto donde hay un borde real (librería, IO, broker) |
| Framework de backtesting externo | Oculta los supuestos (ejecución, comisiones) que aquí queremos ver y controlar |
