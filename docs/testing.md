# Testing

Se aplica junto a [buenas prácticas](good-practices.md): KISS, YAGNI, y el test nunca condiciona el dominio.

## TDD

Todo código de producción nace de un test que falla.

1. **Rojo:** escribe el test del siguiente comportamiento y ejecútalo. Tiene que fallar por el motivo esperado (no por un import roto).
2. **Verde:** implementa lo mínimo para que pase.
3. **Refactor:** limpia con los tests en verde.

Si un código no lo exige ningún test, no se escribe.

## Qué se testea en cada nivel

### Estrategias (`src/tests/domain/strategies/`)

- Cada estrategia tiene un test por comportamiento observable: devuelve `BUY`, `SELL`, `HOLD`, y falla con `InsufficientCandles` si hay menos velas de `min_candles`.
- Se alimentan con velas de `CandlesMother`, con series pensadas para provocar cada señal. Si el calculador usa pandas, el test lo usa real (es rápido y puro): no se mockea nuestro puerto.

### Casos de uso (`src/tests/application/`)

- `Backtester` se prueba con **estrategias de test escritas a mano** (por ejemplo, una que devuelve una lista fija de operaciones): así el resultado esperado se calcula a mano y es exacto, con comisiones y precios de ejecución.
- Se comprueba el resultado completo (`BacktestResult`) construido entero, no campo a campo.
- Casos obligatorios: sin señales, compra y venta con ganancia y con pérdida, comisiones, ejecución en la apertura siguiente, posición abierta liquidada al final, señales redundantes ignoradas, datos insuficientes.

### Infraestructura (`src/tests/infrastructure/`)

- Adaptadores con datos mínimos reales: `CsvCandleSource` lee un CSV temporal (`tmp_path`).
- El calculador de pandas se cubre a través de la estrategia que lo usa; un test propio solo si un comportamiento no se alcanza así.
- Ningún test sale a internet ni a un exchange real.

### Entrada por CLI

Un único test del camino feliz de `apps/backtest.py` con un CSV temporal.

## Datos de test

- **Object Mothers** en `src/tests/domain/candles_mother.py` con métodos con nombre de negocio (`closes_above_cloud()`, `rising()`, `flat()`).
- Las fechas son fijas (`datetime(2024, 1, 1)`), nunca `datetime.now()`: los tests son deterministas.
- Los datos obligatorios se pasan siempre; sin valores por defecto escondidos.

## Comportamiento frente a regresión, y backtest con datos reales

Hay tres tipos de prueba sobre estrategias y motor, y no sustituyen unos a otros:

- **Comportamiento** (`test_strategy_scenarios.py`): afirma lo que una estrategia debe hacer en un escenario sintético (caída, subida, rango), con la regla escrita en un comentario. Si falla, la regla o el código están mal. Un resultado que sorprende se investiga antes de cambiar la expectativa.
- **Regresión** (`test_backtest_regression.py`): no afirma que un resultado sea correcto. Fija el equity final y el número de operaciones de cada estrategia sobre `src/tests/data/regression_daily.csv` (300 velas sintéticas versionadas). Si un cambio del motor los mueve, el test falla y el cambio hay que justificarlo en la PR antes de actualizar los valores.
- **Backtest con datos reales** (`datos/`, ignorado por git): se **mide**, no se afirma. Un número sobre histórico real no es verdad ni mentira para un test: cambia con el periodo y el mercado, y no hay un valor correcto que fijar. Se lanza con el CLI (ver [backtesting](backtesting.md)) y el resultado se discute en la PR, con validación fuera de muestra.

Los datos sintéticos, también los del test de regresión, sirven para probar el código y nunca para concluir que una estrategia funciona.

## Forma de los tests

- pytest, clases `Test<Cosa>` y métodos `test_<comportamiento>_when_<condición>`.
- Preparar, ejecutar y verificar separados por una línea en blanco.
- Se compara el valor completo esperado, no campo a campo.
- `src/tests/` replica la ruta de `src/megamind/`.
