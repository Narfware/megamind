# Backtesting

Un backtest solo vale si sus supuestos son honestos. Estos son los de `Backtester`; cualquier cambio se discute en la PR.

- **Sin mirar al futuro (lookahead).** La estrategia decide en la vela `i` con `candles.up_to(i)`. La orden se ejecuta al **precio de apertura de la vela `i + 1`**, no al cierre con el que se decidió.
- **Solo largos, una posición a la vez.** `BUY` invierte `--position-size` (por defecto 1.0, toda la caja) si no hay posición; `SELL` vende toda la posición si la hay; `HOLD` no hace nada. Las señales redundantes se ignoran. El resto de la caja queda en efectivo y cuenta en el equity.
- **Stop loss (opcional, `--stop-loss`).** El precio del stop es `precio_de_compra * (1 - stop_loss)`. En cada vela con posición abierta, si su **mínimo** toca el stop, la posición se cierra en esa vela:
  - Al precio del stop, aunque la vela cierre por debajo.
  - A la **apertura** si la vela abre ya por debajo del stop (hueco): ese es el precio real al que se podría vender.
  - La orden de la estrategia de esa vela se ignora: no se vende ni se reentra en la misma vela.
  - Si la compra ocurre en la vela y su mínimo toca el stop, la operación se cierra a ese stop en la misma vela.
  - La operación queda con `exit_reason = stop_loss`.
- **Stop dinámico por ATR (opcional, `--trailing-atr` con `--atr-period`).** Es alternativa al stop fijo: no se pueden usar los dos a la vez. Sigue al precio: el stop queda `multiplicador × ATR` por debajo del **máximo** alcanzado desde la compra. El ATR es el de Wilder, con periodo `--atr-period` (14 por defecto).
  - Se evalúa con las mismas reglas de ejecución que el stop fijo: mínimo de la vela, salida al precio del stop o a la apertura si hay hueco, y la orden de la estrategia de esa vela se ignora si el stop salta.
  - El stop inicial es `precio_de_compra − multiplicador × ATR`, con el ATR de la vela en la que se decidió la compra. Si aún no hay ATR, se compra sin stop hasta que lo haya.
  - En cada vela, antes de comprobar el stop, sube a `máximo − multiplicador × ATR` si queda más alto. El máximo es el de las velas ya ejecutadas, sin incluir la que se evalúa, y el ATR es el de la vela de la decisión. **El stop nunca baja.**
  - El ATR solo usa velas hasta la vela de la decisión: sin mirar al futuro.
  - La operación queda con `exit_reason = trailing_stop`, distinto de `stop_loss`.
- **No reentrar tras un stop.** Tras un cierre por stop, los `BUY` se ignoran hasta que la estrategia emita `HOLD` o `SELL`. Sin esta regla, una estrategia que sigue diciendo "comprar" (como Ichimoku mientras el precio está sobre la nube) volvería a entrar en la vela siguiente. Un `HOLD` o `SELL` emitido en la vela del stop ya cuenta para desbloquear.
- **Rentabilidad por operación.** `return_rate` es sobre el capital invertido en esa operación (`--position-size` de la caja), neto de comisiones. El resultado total sí incluye el efectivo que no se invirtió.
- **Comisiones.** `BacktestConfig.fee_rate` se aplica en cada compra y cada venta. Un resultado sin comisiones no vale para comparar estrategias que operan mucho.
- **Comprar y mantener con las mismas reglas de tamaño.** El benchmark usa el mismo `--position-size` pero no aplica ningún stop: compara la estrategia contra quedarse dentro sin más.
- **Posición abierta al final.** Se liquida al cierre de la última vela para que todas las operaciones estén cerradas y el equity final sea real.
- **Calentamiento.** La primera decisión se toma cuando hay `strategy.min_candles` velas.
- **Métricas.** Rentabilidad total, máxima caída (max drawdown), número de operaciones y porcentaje de aciertos. Compara siempre contra *comprar y mantener* (`buy_and_hold_return`), también en máxima caída: `Máxima caída (comprar y mantener)` se calcula sobre la curva del benchmark, sin stops, igual que su rentabilidad.
- **Datos.** CSV con columnas `timestamp,open,high,low,close,volume` en orden cronológico. Los datos sintéticos sirven para probar el código, **nunca** para sacar conclusiones sobre una estrategia.

Un buen resultado en un solo periodo no demuestra nada: antes de operar con dinero hay que validar en periodos y mercados distintos a los usados para ajustar la estrategia.

## Validación fuera de muestra

Con `--split 0.7` las velas se parten en orden cronológico: el 70 % inicial es el tramo de **entrenamiento** y el resto el de **prueba**. El informe muestra el resultado de cada tramo por separado, para detectar estrategias que solo funcionan en el pasado con el que se ajustaron.

- Cada tramo usa solo sus velas, y se calienta por su cuenta: la prueba no usa velas del entrenamiento para sus primeras decisiones. Cada tramo tiene su propia comparación con comprar y mantener.
- Si un tramo tiene menos velas de las que necesita la estrategia, el backtest termina con error y dice cuál es el tramo.
- `--from` y `--to` acotan las velas antes de partirlas (incluye `--from`, excluye `--to`).

**Regla de oro:** no mires el tramo de prueba hasta haber decidido la estrategia y sus parámetros con el de entrenamiento. Cada vez que miras el resultado de la prueba y cambias algo, deja de ser fuera de muestra: a partir de ese momento también la has usado para ajustar.

## Rentabilidad por año

Con `--by-year` cada estrategia añade una tabla con la rentabilidad de cada año natural (UTC), la de la estrategia y la de comprar y mantener, calculada sobre **una sola ejecución continua**: el calentamiento, la posición y el efectivo pasan de un año al siguiente sin reiniciarse.

- La rentabilidad de un año es el equity al último punto del año dividido entre el equity al último punto del año anterior, menos 1. El primer año parte de la caja inicial. Por eso encadenar los años da la rentabilidad total del informe.
- Comprar y mantener se calcula igual, con su propia curva (mismo `--position-size`, sin stops), así que encadenar sus años da la rentabilidad de comprar y mantener del informe.
- El primer y el último año del periodo se marcan `(parcial)`: no son años naturales completos.
- No se combina con `--split` (error de uso). Queda fuera de alcance.

**Por qué no sirve ejecutar cada año con `--from/--to`.** Cada ejecución reinicia el calentamiento y arranca en efectivo. Una posición abierta a final de año se pierde, y la estrategia no ve las velas previas que necesita para decidir. Encadenar años así subestima a la estrategia: con Ichimoku diario, encadenar los años dio ×2,8 frente a ×9,5 de la ejecución completa.

## Filtro de régimen (ADX)

Con `--adx-min 25` cada estrategia elegida se envuelve en un filtro que convierte sus `BUY` en `HOLD` cuando el ADX de la última vela está por debajo del umbral (sin tendencia clara). `--adx-period` fija el periodo del ADX (14 por defecto). El informe nombra la estrategia con el filtro (`ichimoku + adx>=25`).

- **Solo bloquea compras.** Los `SELL` y los `HOLD` pasan siempre: el filtro nunca retiene una posición abierta.
- **Sin mirar al futuro.** El ADX usa solo las velas que recibe la estrategia, hasta la vela actual.
- **Umbral y periodo a priori.** Se fijan antes de ver resultados y no se optimizan. Ajustarlos mirando el backtest convierte el resultado en una prueba dentro de muestra.
- **No es combinar estrategias.** Es una sola estrategia con una condición extra; no vota ni mezcla señales de otras.

## Lanzarlo

```bash
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv --strategy ichimoku --cash 10000 --fee 0.001
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv --strategy sma-cross
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv --strategy ichimoku --stop-loss 0.05 --position-size 0.5
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv --strategy ichimoku --trailing-atr 3
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv --strategy sma-cross --split 0.7
uv run python -m megamind.apps.backtest --csv datos/btc_1d.csv --strategy ichimoku --by-year
```
