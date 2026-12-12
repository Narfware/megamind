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
  - **Sharpe** sobre los retornos entre puntos de la curva de equity, sin tasa libre de riesgo y con desviación muestral. Se anualiza con los periodos reales de la curva (retornos por año de su duración, con un año de 365 días), así que vale para velas de cualquier intervalo. Su error estándar aproximado es `1 / √años`. Con curva plana es 0; con menos de dos retornos no está disponible.
  - **Media por operación** es el retorno neto medio, y **coste medio por operación** las comisiones de entrada y salida sobre el capital invertido. Sin operaciones, ambas se muestran como no disponibles.
- **Datos.** CSV con columnas `timestamp,open,high,low,close,volume` en orden cronológico. Los datos sintéticos sirven para probar el código, **nunca** para sacar conclusiones sobre una estrategia.

Un buen resultado en un solo periodo no demuestra nada: antes de operar con dinero hay que validar en periodos y mercados distintos a los usados para ajustar la estrategia.

Cada experimento nuevo añade sus filas en [`docs/registro-variantes.md`](registro-variantes.md) en la misma PR: sin esa cuenta no se puede descontar la búsqueda.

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

## Posiciones cortas

Con `--short` el backtest acepta posiciones cortas: un `SELL` abre un corto y un `BUY` lo cierra. Sin el flag, `SELL` solo cierra largas y el resultado no cambia. El informe pasa a mostrar `Operaciones: 12 (7 largas, 5 cortas)`.

- **A 1x.** El corto usa solo la caja que ya tiene la estrategia (`--position-size` de la caja). No hay apalancamiento ni préstamo de margen: el equity del corto es la caja más la ganancia o pérdida de precio, y nunca baja de cero al liquidarse.
- **Comisión de entrada descontada de la garantía.** Al abrir se retiene la comisión sobre la garantía, y al cerrar se cobra otra sobre el valor de cierre. Así el ida y vuelta cuesta dos comisiones, como en una larga.
- **Financiación con `--funding-rate`.** Cada vela que el corto está abierto se cobra `--funding-rate` sobre su valor, descontado de la garantía (no de la caja libre, que a 1x es casi cero). El cobro usa el precio de apertura de la vela: la posición que entra en una vela paga desde la siguiente. Debe ser ≥ 0; un valor negativo se rechaza con error de uso. Con `--funding-rate` sin `--short` también es error de uso.
- **Liquidación.** Un corto a 1x se liquida cuando el precio sube hasta el nivel que consume toda la garantía restante:
  - **Precio de liquidación** = `entrada + (unidades · entrada − financiación) / unidades`, donde *financiación* es lo cobrado hasta ese momento en esa posición, en moneda. Sin financiación es `2 × entrada`; cada cobro lo acerca a la entrada.
  - **Stop frente a liquidación: gana el más cercano al precio.** Para un corto es el nivel más bajo. Si coinciden, sale el stop (`stop_loss` o `trailing_stop`). Sin stop, o con un trailing aún sin ATR, siempre sale la liquidación.
  - Se evalúa con la financiación de la apertura de la vela ya cobrada, pero la vela en que entra el corto todavía no paga financiación: el nivel en esa vela es `2 × entrada`.
  - La salida es `ExitReason.LIQUIDATION`. Como con un stop, se ejecuta al nivel o a la apertura si la vela ya abre más allá, y nunca pierde más que la garantía.
- **Sin reentrada inmediata.** Tras un stop o una liquidación en un lado, el backtest no vuelve a abrir en ese mismo lado hasta que la estrategia emita otra cosa (un `HOLD` o la señal contraria). Así una tendencia que sigue en la misma dirección no reabre la misma operación a cada vela.
- **Funciona con el resto.** `--split`, `--from/--to`, `--by-year`, `--adx-min`, `--stop-loss` y `--trailing-atr` se aplican a los cortos con la misma geometría de stops en espejo (el stop dinámico sigue al mínimo, no sube tras un rebote).

**Lo que no se modela.** Disponibilidad y coste de préstamo del activo; tasa de financiación variable en el tiempo (aquí es una constante); margen de mantenimiento y liquidación parcial; precio de marca de los perpetuos; apalancamiento por encima de 1x. Un resultado de cortos es, por tanto, una cota optimista de lo que cobraría una operativa real con esos costes.

## Validación de Ichimoku diario (BTC y ETH)

Primer resultado documentado con el protocolo de evaluación de la épica #1 (parámetros fijados a priori, siempre contra comprar y mantener). Ichimoku con sus parámetros clásicos, velas diarias, sin ADX ni trailing, comisión 0,1 %, caja 10.000 USDT, sin ajustar nada. Se compara con comprar y mantener usando `--by-year`.

**Criterio fijado antes de ejecutar** (issue #29): Ichimoku se considera confirmada en un activo si (1) su caída máxima es menor que la de comprar y mantener y (2) en cada año en que comprar y mantener pierde, Ichimoku pierde menos o gana.

| Datos | Rentabilidad | Comprar y mantener | Caída máx. | Caída máx. (C&M) | Años en que C&M pierde | Resultado |
| --- | --- | --- | --- | --- | --- | --- |
| BTC 2017-09 → 2020-02 | +33,6 % | +10,8 % | 66,7 % | 83,2 % | 2018: −51 % frente a −73 % | Confirmada |
| BTC 2020-03 → 2026-11 | +848,9 % | +514,5 % | 46,7 % | 76,6 % | 2022: −27 % frente a −64 %; 2025: +10 % frente a −6 %; 2026: +11 % frente a −32 % | Confirmada |
| ETH 2017-09 → 2020-02 | +106,4 % | −34,6 % | 70,5 % | 94,0 % | 2018: −22 % frente a −82 %; **2019: −8,6 % frente a −1,7 %** | **No confirmada** |
| ETH 2020-03 → 2026-11 | +942,8 % | +702,9 % | 74,6 % | 79,3 % | 2022: −47 % frente a −67 %; 2025: +67 % frente a −11 %; 2026: −9 % frente a −44 % | Confirmada |

Los años parciales son 2017 y 2020 en los tramos antiguos y 2020 y 2026 en los recientes. La tabla solo cita los años que cuentan para el criterio y algún ejemplo alcista; la rentabilidad de todos los años sale de ejecutar `--by-year` (ver «Lanzarlo») sobre cada CSV. Los datos diarios anteriores a 2020 se descargaron sin huecos, así que no hizo falta `--allow-gaps`.

### Qué se concluye

- **Limitó las pérdidas en la mayoría de los años bajistas.** En 2018, 2022, 2025 y 2026 (parcial) pierde menos que comprar y mantener o gana, con la excepción de ETH 2019. Las caídas de 2025 son moderadas (−6 % en BTC y −11 % en ETH) y 2026 es un año sin cerrar. La caída máxima es menor en los cuatro tramos, aunque en ETH 2020-2026 por poco (74,6 % frente a 79,3 %).
- **Falla un criterio.** En ETH 2017-2020 la condición 2 no se cumple por 2019: pierde un 8,6 % frente a un 1,7 % de comprar y mantener. Por el criterio fijado, la estrategia no queda confirmada en ese tramo, y así se documenta. Esta validación no explica por qué falla ese año.
- **Renuncia a mucha subida.** En los años alcistas se queda por debajo (por ejemplo ETH 2021: +174 % frente a +399 %; BTC 2023: +61 % frente a +156 %).

### Qué no se puede concluir

- **Los tramos no son independientes.** BTC y ETH están muy correlacionados, así que ni ETH 2020-2026 es una confirmación independiente de BTC 2020-2026 ni ETH 2017-2020 lo es de BTC 2017-2020. Lo único que no se vio al elegir la estrategia son los tramos de 2017-2020.
- **Años parciales.** 2026 solo llega hasta noviembre y es uno de los años bajistas de las dos filas de 2020-2026 (BTC y ETH). Sin él, ambas filas seguirían confirmadas por la caída máxima y por 2022 y 2025, pero el resultado de 2026 es provisional.
- **Calentamiento.** Ichimoku necesita 78 velas antes de decidir, y comprar y mantener parte de la primera decisión y no de la primera vela. Las rentabilidades totales de la tabla son comparables entre sí, no con el primer cierre de cada archivo.
- **Fechas de inicio y fin.** Los resultados de cada tramo dependen de dónde empieza y acaba (por ejemplo, el +10,8 % de comprar y mantener en BTC 2017-2020 depende de partir de 2017-09).
- **Pocas operaciones.** Entre 9 y 26 por tramo; los resultados dependen de unas pocas operaciones grandes.
- **Selección.** Ichimoku diario se eligió entre varias estrategias, variantes y timeframes probados sobre BTC 2020-2026. El resultado de ese tramo está contaminado por esa elección.
- **Un solo mercado y la comisión de partida (0,1 %).** No se ha probado con otros activos (la plata no está en el spot de Binance) ni con comisiones reales.

### Siguiente paso

Es una candidata razonable para investigar más, no una estrategia validada. Lo siguiente es el slice de posiciones cortas (#30) y probar otros activos si hay una fuente de datos.

## Validación de la tendencia multi-horizonte (BTC y ETH diario)

Resultado de la issue #43: la votación de cuatro horizontes (`trend-vote-fast` 10/30/60/120, `trend-vote` 20/50/100/200, `trend-vote-slow` 30/75/150/300; ver `docs/investigacion-tendencia-volatilidad.md`, sección 3) sobre los mismos tramos diarios que Ichimoku. Solo largos, tamaño fijo, caja 10.000 USDT, ejecución a la apertura siguiente, comisión 0,1 % y 0,2 % por lado. Se ejecutaron **todas** las celdas (3 variantes × 2 comisiones × 4 tramos); no se eligió ninguna. Controles: `sma-100` (cierre contra media de 100) e Ichimoku diario.

**Criterio fijado antes de ejecutar** (comentario en la issue #43, aprobado por el usuario): (1) la caída máxima es menor que la de comprar y mantener en cada tramo; (2) en cada **año completo** en que comprar y mantener pierde, la estrategia pierde menos o gana; (3) ambas condiciones se cumplen en **todas** las celdas. Si falla alguna, el resultado es «no confirmada»; si se cumplen todas, «no refutada», nunca «demostrada».

**Comisión 0,1 % por lado**

| Datos | Estrategia | Rentab. | C&M | Caída máx. | Caída máx. (C&M) | Sharpe (± error est.) | Oper. | Media por oper. | Coste medio por oper. | Años completos en que C&M pierde y la estrategia no gana ni pierde menos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BTC 2017-09 → 2020-02 | `trend-vote-fast` | +5,4 % | −40,8 % | 61,6 % | 81,2 % | 0,32 (± 0,68) | 36 | +1,9 % | 0,20 % | — |
|  | `trend-vote` | +91,8 % | −1,0 % | 38,0 % | 67,4 % | 0,94 (± 0,72) | 20 | +6,8 % | 0,21 % | — |
|  | `trend-vote-slow` | +95,7 % | +38,7 % | 39,5 % | 61,8 % | 1,04 (± 0,77) | 10 | +10,9 % | 0,21 % | — |
|  | `sma-100` | +17,3 % | −42,0 % | 64,1 % | 83,2 % | 0,40 (± 0,67) | 15 | +5,5 % | 0,21 % | — |
|  | `ichimoku` | +33,6 % | +10,8 % | 66,7 % | 83,2 % | 0,50 (± 0,66) | 10 | +10,2 % | 0,21 % | — |
| BTC 2020-03 → 2026-11 | `trend-vote-fast` | +1062,4 % | +552,6 % | 61,8 % | 76,6 % | 1,11 (± 0,39) | 91 | +6,0 % | 0,21 % | — |
|  | **`trend-vote`** | +660,8 % | +443,1 % | 60,7 % | 76,6 % | 0,98 (± 0,40) | 70 | +6,8 % | 0,21 % | 2025: −10,6 % frente a −6,3 % |
|  | **`trend-vote-slow`** | +310,2 % | +140,7 % | 57,5 % | 76,6 % | 0,77 (± 0,41) | 42 | +5,4 % | 0,21 % | 2025: −7,7 % frente a −6,3 % |
|  | `sma-100` | +1051,0 % | +508,2 % | 38,5 % | 76,6 % | 1,12 (± 0,39) | 44 | +11,5 % | 0,21 % | — |
|  | `ichimoku` | +848,9 % | +514,5 % | 46,7 % | 76,6 % | 1,04 (± 0,39) | 26 | +17,5 % | 0,22 % | — |
| ETH 2017-09 → 2020-02 | `trend-vote-fast` | +55,2 % | −70,4 % | 64,6 % | 94,0 % | 0,64 (± 0,68) | 33 | +2,9 % | 0,20 % | — |
|  | `trend-vote` | +46,1 % | −61,1 % | 57,4 % | 89,8 % | 0,63 (± 0,72) | 15 | +4,5 % | 0,20 % | — |
|  | **`trend-vote-slow`** | −5,5 % | −50,9 % | 62,7 % | 83,2 % | 0,22 (± 0,77) | 19 | +0,5 % | 0,20 % | 2019: −27,8 % frente a −1,7 % |
|  | `sma-100` | +204,1 % | −52,9 % | 54,9 % | 94,0 % | 1,09 (± 0,67) | 7 | +21,9 % | 0,22 % | — |
|  | **`ichimoku`** | +106,3 % | −34,5 % | 70,5 % | 94,0 % | 0,81 (± 0,66) | 9 | +16,7 % | 0,22 % | 2019: −8,6 % frente a −1,7 % |
| ETH 2020-03 → 2026-11 | `trend-vote-fast` | +1759,1 % | +639,1 % | 65,0 % | 79,3 % | 1,07 (± 0,39) | 99 | +5,4 % | 0,21 % | — |
|  | `trend-vote` | +917,9 % | +355,3 % | 69,5 % | 79,3 % | 0,92 (± 0,40) | 63 | +9,9 % | 0,21 % | — |
|  | `trend-vote-slow` | +417,7 % | +165,2 % | 69,0 % | 79,3 % | 0,76 (± 0,41) | 42 | +7,8 % | 0,21 % | — |
|  | `sma-100` | +747,8 % | +574,7 % | 74,5 % | 79,3 % | 0,86 (± 0,39) | 53 | +11,1 % | 0,21 % | — |
|  | `ichimoku` | +942,8 % | +702,9 % | 74,5 % | 79,3 % | 0,92 (± 0,39) | 21 | +25,8 % | 0,23 % | — |

**Comisión 0,2 % por lado**

| Datos | Estrategia | Rentab. | C&M | Caída máx. | Caída máx. (C&M) | Sharpe (± error est.) | Oper. | Media por oper. | Coste medio por oper. | Años completos en que C&M pierde y la estrategia no gana ni pierde menos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BTC 2017-09 → 2020-02 | `trend-vote-fast` | −1,9 % | −41,0 % | 63,2 % | 81,2 % | 0,26 (± 0,68) | 36 | +1,7 % | 0,40 % | — |
|  | `trend-vote` | +84,3 % | −1,2 % | 39,7 % | 67,4 % | 0,89 (± 0,72) | 20 | +6,5 % | 0,41 % | — |
|  | `trend-vote-slow` | +91,8 % | +38,4 % | 39,9 % | 61,8 % | 1,02 (± 0,77) | 10 | +10,6 % | 0,42 % | — |
|  | `sma-100` | +13,8 % | −42,1 % | 64,8 % | 83,2 % | 0,38 (± 0,67) | 15 | +5,3 % | 0,41 % | — |
|  | `ichimoku` | +30,9 % | +10,5 % | 67,0 % | 83,2 % | 0,49 (± 0,66) | 10 | +9,9 % | 0,42 % | — |
| BTC 2020-03 → 2026-11 | `trend-vote-fast` | +868,7 % | +551,3 % | 63,4 % | 76,6 % | 1,04 (± 0,39) | 91 | +5,7 % | 0,41 % | — |
|  | **`trend-vote`** | +561,2 % | +442,0 % | 61,9 % | 76,6 % | 0,92 (± 0,40) | 70 | +6,5 % | 0,41 % | 2025: −13,6 % frente a −6,3 % |
|  | **`trend-vote-slow`** | +277,1 % | +140,3 % | 58,4 % | 76,6 % | 0,74 (± 0,41) | 42 | +5,2 % | 0,41 % | 2025: −9,3 % frente a −6,3 % |
|  | `sma-100` | +953,9 % | +507,0 % | 39,1 % | 76,6 % | 1,09 (± 0,39) | 44 | +11,3 % | 0,42 % | — |
|  | `ichimoku` | +800,8 % | +513,3 % | 47,1 % | 76,6 % | 1,02 (± 0,39) | 26 | +17,3 % | 0,44 % | — |
| ETH 2017-09 → 2020-02 | `trend-vote-fast` | +45,3 % | −70,5 % | 66,1 % | 94,0 % | 0,59 (± 0,68) | 33 | +2,7 % | 0,41 % | — |
|  | `trend-vote` | +41,8 % | −61,1 % | 58,2 % | 89,8 % | 0,60 (± 0,72) | 15 | +4,3 % | 0,41 % | — |
|  | **`trend-vote-slow`** | −9,0 % | −51,0 % | 63,5 % | 83,2 % | 0,18 (± 0,77) | 19 | +0,3 % | 0,40 % | 2019: −30,4 % frente a −1,7 % |
|  | `sma-100` | +199,9 % | −53,0 % | 55,1 % | 94,0 % | 1,08 (± 0,67) | 7 | +21,6 % | 0,44 % | — |
|  | **`ichimoku`** | +102,7 % | −34,7 % | 70,8 % | 94,0 % | 0,80 (± 0,66) | 9 | +16,4 % | 0,43 % | 2019: −9,5 % frente a −1,7 % |
| ETH 2020-03 → 2026-11 | `trend-vote-fast` | +1424,7 % | +637,6 % | 65,5 % | 79,3 % | 1,01 (± 0,39) | 99 | +5,2 % | 0,41 % | — |
|  | `trend-vote` | +797,2 % | +354,4 % | 70,8 % | 79,3 % | 0,89 (± 0,40) | 63 | +9,7 % | 0,42 % | — |
|  | `trend-vote-slow` | +375,9 % | +164,7 % | 69,9 % | 79,3 % | 0,74 (± 0,41) | 42 | +7,6 % | 0,42 % | — |
|  | `sma-100` | +662,4 % | +573,3 % | 75,4 % | 79,3 % | 0,83 (± 0,39) | 53 | +10,9 % | 0,42 % | — |
|  | `ichimoku` | +899,8 % | +701,3 % | 74,9 % | 79,3 % | 0,90 (± 0,39) | 21 | +25,5 % | 0,45 % | — |

Los años parciales (los extremos de cada tramo) no cuentan para el criterio. «C&M» parte de la primera decisión de cada estrategia, así que su cifra varía un poco entre filas del mismo tramo (calentamiento: 120, 200, 300, 100 o 78 velas). Las comparaciones válidas son dentro de cada fila. Las filas en negrita son las que incumplen la condición 2. El coste medio por operación es ≈ 0,20-0,23 % con comisión del 0,1 % y ≈ 0,40-0,45 % con el 0,2 %; el error estándar del Sharpe es ≈ 0,39-0,41 en 2020-2026 y ≈ 0,66-0,77 en 2017-2020 en todas las celdas.

### Qué se concluye

- **Condición 1 (caída máxima): se cumple en las 40 celdas**, controles incluidos. Pero el margen es corto en varias (ETH 2020-2026: entre 65,0 % y 75,4 % frente a 79,3 %) y la caída de la estrategia sigue siendo de 55-75 % en muchas celdas: reduce la caída máxima, no la elimina.
- **Condición 2 (años bajistas): falla en dos de las tres variantes.** `trend-vote` pierde en BTC 2025 (−10,6 % frente a −6,3 %) y `trend-vote-slow` en BTC 2025 (−7,7 % frente a −6,3 %) y ETH 2019 (−27,8 % frente a −1,7 %), con las dos comisiones. `trend-vote-fast` cumple las dos condiciones en todas las celdas. Resultado fijado por el criterio: **la familia queda «no confirmada»** (la condición 3 exige todas las celdas).
- **`trend-vote-fast` no se puede presentar como la ganadora.** Que cumpla es un resultado que se ve **después** de mirar las tres variantes; elegirla ahora sería ajustar el criterio a los datos. Además es la que más opera (33-99 operaciones por celda) y en BTC 2017-2020 apenas gana (+5,4 % con 0,1 %; −1,9 % con 0,2 %, Sharpe 0,32 y 0,26).
- **El control `sma-100` cumple todo, con un solo parámetro**, y el ensemble no mejora ese resultado según el criterio fijado: `sma-100` pasa las 8 celdas (4 tramos × 2 comisiones) y la familia de votación no. En Sharpe el panorama es mixto y depende de la variante (por ejemplo, en BTC 2017-2020 `sma-100` supera a `trend-vote-fast` pero no a `trend-vote` ni a `trend-vote-slow`; en ETH 2020-2026 supera a `trend-vote-slow` pero no a `trend-vote-fast` ni a `trend-vote`), con diferencias dentro del error estándar. En estos datos no hay evidencia a favor de la hipótesis (b) del documento de diseño («votar reduce la dependencia de un parámetro»); un solo control que pasa no la contrasta ni la refuta.
- **Ichimoku sigue sin confirmar ETH 2017-2020** (2019: −8,6 % frente a −1,7 %), como en #29.
- **Duplicar la comisión (0,1 % → 0,2 %) no cambia ningún veredicto de las condiciones 1 y 2**, aunque recorta bastante la rentabilidad de las variantes que más operan (por ejemplo `trend-vote-fast` en BTC 2020-2026: +1062,4 % → +868,7 %).

### Qué no se puede concluir

- **El error estándar del Sharpe es ≈ 0,4 en 2020-2026 y ≈ 0,66-0,77 en 2017-2020** (1/√años). Diferencias de Sharpe de 0,1-0,3 entre estrategias no son distinguibles de cero.
- **Los tramos no son independientes** (BTC y ETH correlacionados) y hay **pocas operaciones** en las variantes lentas (10-42 por celda en `trend-vote-slow`, 7-53 en `sma-100`): los resultados dependen de unos pocos movimientos grandes.
- **`sma-100` pasa, pero no es una candidata validada.** Se fijó a priori como control (el 100 viene del documento de diseño), pero es una variante más sobre unos datos en los que ya se probaron muchas estrategias, parámetros y marcos temporales (más que las cinco de esta tabla; no se ha contado exactamente). Un resultado favorable aquí es «no refutada», no evidencia de ventaja.
- **No se calculó el Deflated Sharpe**: sus fórmulas aún no están contrastadas con el original (`docs/investigacion-tendencia-volatilidad.md`, sección 4).
- **Un solo mercado y comisión simulada.** Spot BTC y ETH en Binance diario, sin deslizamiento, sin otros activos.
- **2026 es parcial** (llega hasta noviembre) y, como cualquier año parcial, no cuenta para el criterio.

### Siguiente paso

No hay evidencia de que votar entre horizontes mejore a una sola media de 100 días en estos datos. La etapa 2 (dimensionado por volatilidad, exposición variable) **queda sin respaldo y se aplaza**: el documento de diseño la condicionaba a que la etapa 1 aguantara, y no aguantó con el criterio fijado. Lo razonable es reservar un tramo sin tocar antes de seguir probando variantes, y contar cuántas se han probado.

## Datos reservados (corte 2026-12-01)

Las velas con apertura desde el 1 de diciembre de 2026 (00:00 UTC) están **reservadas**: el backtest no las usa salvo que se pida con `--include-reserved`.

- **Por qué.** Los datos que ya tenemos están contaminados: casi todos los análisis han mirado 2025 y 2026, así que ningún resultado sobre ellos es fuera de muestra de verdad. Los datos posteriores al corte son la única reserva limpia, y el corte protege lo que se descargue a partir de ahora.
- **Sin el flag**, el CLI descarta esas velas antes de aplicar `--from/--to` y `--split`, y avisa por stderr de cuántas descarta. Si el CSV no tiene velas posteriores al corte, no avisa.
- **Con `--include-reserved`** usa todas y el informe empieza con una línea `Incluye datos reservados (...)`.
- **`--from` dentro de lo reservado** (en o después del corte) da error de uso sin el flag. Un rango que empieza antes del corte y acaba después se recorta en el corte, con el aviso.
- La fecha vive en una única constante, `RESERVED_FROM` en `apps/backtest.py`.
- Usar datos reservados para validar una estrategia es una decisión aparte, que se discute antes de hacerla.

## Lanzarlo

```bash
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv --strategy ichimoku --cash 10000 --fee 0.001
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv --strategy sma-cross
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv --strategy ichimoku --stop-loss 0.05 --position-size 0.5
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv --strategy ichimoku --trailing-atr 3
uv run python -m megamind.apps.backtest --csv datos/btc_1h.csv --strategy sma-cross --split 0.7
uv run python -m megamind.apps.backtest --csv datos/btc_1d.csv --strategy ichimoku --by-year
uv run python -m megamind.apps.backtest --csv datos/btc_1d.csv --strategy ichimoku --short --by-year
```
