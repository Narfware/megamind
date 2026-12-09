# Backtesting

Un backtest solo vale si sus supuestos son honestos. Estos son los de `Backtester`; cualquier cambio se discute en la PR.

- **Sin mirar al futuro (lookahead).** La estrategia decide en la vela `i` con `candles.up_to(i)`. La orden se ejecuta al **precio de apertura de la vela `i + 1`**, no al cierre con el que se decidió.
- **Solo largos, todo dentro o todo fuera.** `BUY` invierte toda la caja si no hay posición; `SELL` vende toda la posición si la hay; `HOLD` no hace nada. Las señales redundantes se ignoran.
- **Comisiones.** `BacktestConfig.fee_rate` se aplica en cada compra y cada venta. Un resultado sin comisiones no vale para comparar estrategias que operan mucho.
- **Posición abierta al final.** Se liquida al cierre de la última vela para que todas las operaciones estén cerradas y el equity final sea real.
- **Calentamiento.** La primera decisión se toma cuando hay `strategy.min_candles` velas.
- **Métricas.** Rentabilidad total, máxima caída (max drawdown), número de operaciones y porcentaje de aciertos. Compara siempre contra *comprar y mantener* (`buy_and_hold_return`).
- **Datos.** CSV con columnas `timestamp,open,high,low,close,volume` en orden cronológico. Los datos sintéticos sirven para probar el código, **nunca** para sacar conclusiones sobre una estrategia.

Un buen resultado en un solo periodo no demuestra nada: antes de operar con dinero hay que validar en periodos y mercados distintos a los usados para ajustar la estrategia.

## Lanzarlo

```bash
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv --strategy ichimoku --cash 10000 --fee 0.001
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv --strategy sma-cross
```
