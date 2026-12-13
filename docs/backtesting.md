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

## Validación de los candidatos congelados en activos no vistos (BNB, SOL, XRP y LTC)

Resultado de la issue #51. Los candidatos se congelaron con los parámetros de BTC y ETH y se ejecutaron sin ajustar nada sobre cuatro activos que no se usaron para elegirlos: `ichimoku` (9/26/52), `sma-100`, `trend-vote-fast` (10/30/60/120), `trend-vote` (20/50/100/200) y `trend-vote-slow` (30/75/150/300). Velas diarias de `data-api.binance.vision`, una ejecución continua por activo desde el primer dato hasta 2026-11-30 (el corte de datos reservados deja fuera lo posterior), solo largos, caja 10.000 USDT, comisión 0,1 % y 0,2 % por lado, `--by-year`. Los cuatro históricos se descargaron sin huecos. La fecha de inicio de cada par es la de su primera vela disponible: el descargador rechaza un rango que empieza antes del listado y su mensaje de error da esa fecha, así que no se miró ningún dato de rendimiento para elegirla.

| Activo | Rango | 
| --- | --- |
| BNB/USDT | 2017-11-06 → 2026-11-30 (3.312 velas) |
| SOL/USDT | 2020-08-11 → 2026-11-30 (2.303 velas) |
| XRP/USDT | 2018-05-04 → 2026-11-30 (3.133 velas) |
| LTC/USDT | 2017-12-13 → 2026-11-30 (3.275 velas) |

**Criterio fijado antes de descargar o ejecutar nada** (comentario en la issue #51): una celda es candidato × activo × comisión (8 por candidato). Una celda cumple si (1) su caída máxima es menor que la de comprar y mantener y (2) en cada año completo en que comprar y mantener pierde, el candidato gana o pierde menos. Un candidato «aguanta» solo si cumple en las 8 celdas. «Aguanta» significaría «no refutada», no «validada».

**Comisión 0,1 % por lado**

| Activo | Candidato | Rentab. | C&M | Caída máx. | Caída máx. (C&M) | Sharpe (± error est.) | Oper. | Media por oper. | Coste medio por oper. | Años completos en que C&M pierde y el candidato no gana ni pierde menos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BNB | `trend-vote-fast` | +3303,6 % | +5390,0 % | 69,7 % | 76,1 % | 0,92 (± 0,34) | 144 | +9,4 % | 0,21 % | — |
|  | `trend-vote` | +7054,6 % | +4150,2 % | 74,3 % | 76,1 % | 1,07 (± 0,34) | 98 | +15,1 % | 0,22 % | — |
|  | **`trend-vote-slow`** | +4497,0 % | +4722,4 % | 77,3 % **✗** | 76,1 % | 1,01 (± 0,35) | 68 | +26,3 % | 0,23 % | — |
|  | **`sma-100`** | +5477,9 % | +6051,2 % | 77,3 % **✗** | 76,1 % | 1,00 (± 0,34) | 70 | +20,7 % | 0,22 % | 2022: −52,5 % frente a −51,8 % |
|  | `ichimoku` | +9618,2 % | +4186,6 % | 67,7 % | 76,1 % | 1,10 (± 0,34) | 32 | +46,7 % | 0,25 % | — |
| SOL | `trend-vote-fast` | +20983,0 % | +4262,9 % | 72,4 % | 96,3 % | 1,47 (± 0,41) | 95 | +25,2 % | 0,23 % | — |
|  | `trend-vote` | +1364,2 % | +433,1 % | 72,8 % | 96,3 % | 0,98 (± 0,42) | 75 | +12,8 % | 0,21 % | — |
|  | `trend-vote-slow` | +508,8 % | +71,6 % | 75,4 % | 96,3 % | 0,81 (± 0,43) | 61 | +13,9 % | 0,21 % | — |
|  | `sma-100` | +2389,8 % | +3328,9 % | 85,1 % | 96,3 % | 1,06 (± 0,41) | 56 | +27,9 % | 0,23 % | — |
|  | `ichimoku` | +8193,0 % | +4139,3 % | 78,0 % | 96,3 % | 1,31 (± 0,41) | 21 | +84,7 % | 0,28 % | — |
| XRP | **`trend-vote-fast`** | +4,8 % | +180,7 % | 88,2 % **✗** | 83,2 % | 0,38 (± 0,35) | 144 | +2,8 % | 0,20 % | 2025: −29,2 % frente a −11,6 % |
|  | **`trend-vote`** | −67,8 % | +95,1 % | 91,9 % **✗** | 83,2 % | 0,17 (± 0,35) | 109 | +1,2 % | 0,20 % | 2025: −35,5 % frente a −11,6 % |
|  | **`trend-vote-slow`** | +141,6 % | +203,1 % | 78,8 % | 83,2 % | 0,53 (± 0,36) | 82 | +4,1 % | 0,20 % | 2025: −14,1 % frente a −11,6 % |
|  | **`sma-100`** | −76,2 % | +216,8 % | 92,3 % **✗** | 83,2 % | 0,11 (± 0,35) | 82 | +1,1 % | 0,20 % | 2025: −24,5 % frente a −11,6 % |
|  | **`ichimoku`** | +15,7 % | +111,8 % | 83,8 % **✗** | 83,2 % | 0,35 (± 0,35) | 44 | +6,3 % | 0,21 % | 2025: −17,8 % frente a −11,6 % |
| LTC | **`trend-vote-fast`** | −14,6 % | −63,0 % | 92,2 % **✗** | 89,7 % | 0,30 (± 0,34) | 150 | +1,7 % | 0,20 % | 2025: −42,5 % frente a −25,6 % |
|  | **`trend-vote`** | +87,1 % | −46,1 % | 84,5 % | 89,7 % | 0,44 (± 0,34) | 102 | +3,1 % | 0,20 % | 2025: −28,1 % frente a −25,6 % |
|  | `trend-vote-slow` | +5,5 % | −26,6 % | 87,2 % | 89,7 % | 0,35 (± 0,35) | 78 | +2,7 % | 0,20 % | — |
|  | **`sma-100`** | −12,8 % | −73,2 % | 90,9 % **✗** | 89,7 % | 0,28 (± 0,34) | 70 | +2,8 % | 0,20 % | 2025: −25,6 % frente a −25,6 % |
|  | **`ichimoku`** | +36,5 % | −78,3 % | 92,1 % **✗** | 89,7 % | 0,37 (± 0,34) | 37 | +5,5 % | 0,21 % | 2025: −54,5 % frente a −25,6 % |

**Comisión 0,2 % por lado**

| Activo | Candidato | Rentab. | C&M | Caída máx. | Caída máx. (C&M) | Sharpe (± error est.) | Oper. | Media por oper. | Coste medio por oper. | Años completos en que C&M pierde y el candidato no gana ni pierde menos |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| BNB | **`trend-vote-fast`** | +2450,8 % | +5379,0 % | 71,7 % | 76,1 % | 0,87 (± 0,34) | 144 | +9,2 % | 0,42 % | 2022: −52,2 % frente a −51,8 % |
|  | **`trend-vote`** | +5779,4 % | +4141,7 % | 76,3 % **✗** | 76,1 % | 1,03 (± 0,34) | 98 | +14,9 % | 0,43 % | — |
|  | **`trend-vote-slow`** | +3911,7 % | +4712,8 % | 78,5 % **✗** | 76,1 % | 0,98 (± 0,35) | 68 | +26,1 % | 0,45 % | — |
|  | **`sma-100`** | +4748,2 % | +6038,9 % | 78,5 % **✗** | 76,1 % | 0,98 (± 0,34) | 70 | +20,4 % | 0,44 % | 2022: −54,3 % frente a −51,8 % |
|  | `ichimoku` | +9014,9 % | +4178,0 % | 68,5 % | 76,1 % | 1,09 (± 0,34) | 32 | +46,4 % | 0,49 % | — |
| SOL | `trend-vote-fast` | +17329,8 % | +4254,2 % | 73,3 % | 96,3 % | 1,43 (± 0,41) | 95 | +25,0 % | 0,45 % | — |
|  | `trend-vote` | +1160,0 % | +432,0 % | 75,0 % | 96,3 % | 0,95 (± 0,42) | 75 | +12,6 % | 0,43 % | — |
|  | `trend-vote-slow` | +438,7 % | +71,3 % | 76,8 % | 96,3 % | 0,78 (± 0,43) | 61 | +13,7 % | 0,43 % | — |
|  | `sma-100` | +2125,6 % | +3322,0 % | 85,6 % | 96,3 % | 1,03 (± 0,41) | 56 | +27,7 % | 0,46 % | — |
|  | `ichimoku` | +7851,4 % | +4130,9 % | 78,3 % | 96,3 % | 1,30 (± 0,41) | 21 | +84,3 % | 0,57 % | — |
| XRP | **`trend-vote-fast`** | −21,4 % | +180,1 % | 89,6 % **✗** | 83,2 % | 0,33 (± 0,35) | 144 | +2,6 % | 0,41 % | 2025: −31,9 % frente a −11,6 % |
|  | **`trend-vote`** | −74,1 % | +94,7 % | 92,7 % **✗** | 83,2 % | 0,13 (± 0,35) | 109 | +1,0 % | 0,40 % | 2025: −37,5 % frente a −11,6 % |
|  | **`trend-vote-slow`** | +105,0 % | +202,4 % | 80,4 % | 83,2 % | 0,50 (± 0,36) | 82 | +3,9 % | 0,41 % | 2025: −15,3 % frente a −11,6 % |
|  | **`sma-100`** | −79,8 % | +216,2 % | 93,3 % **✗** | 83,2 % | 0,08 (± 0,35) | 82 | +0,9 % | 0,40 % | 2025: −26,4 % frente a −11,6 % |
|  | **`ichimoku`** | +6,0 % | +111,3 % | 84,3 % **✗** | 83,2 % | 0,33 (± 0,35) | 44 | +6,1 % | 0,41 % | 2025: −18,8 % frente a −11,6 % |
| LTC | **`trend-vote-fast`** | −36,8 % | −63,1 % | 93,7 % **✗** | 89,7 % | 0,25 (± 0,34) | 150 | +1,5 % | 0,40 % | 2022: −52,9 % frente a −52,1 %; 2025: −44,9 % frente a −25,6 % |
|  | **`trend-vote`** | +52,5 % | −46,3 % | 86,6 % | 89,7 % | 0,41 (± 0,34) | 102 | +2,9 % | 0,41 % | 2025: −30,3 % frente a −25,6 % |
|  | `trend-vote-slow` | −9,8 % | −26,7 % | 88,2 % | 89,7 % | 0,32 (± 0,35) | 78 | +2,5 % | 0,41 % | — |
|  | **`sma-100`** | −24,2 % | −73,3 % | 91,6 % **✗** | 89,7 % | 0,26 (± 0,34) | 70 | +2,6 % | 0,41 % | 2025: −27,4 % frente a −25,6 % |
|  | **`ichimoku`** | +26,8 % | −78,3 % | 92,5 % **✗** | 89,7 % | 0,36 (± 0,34) | 37 | +5,2 % | 0,41 % | 2025: −55,1 % frente a −25,6 % |

Los años parciales (el primero de cada activo y 2026) no cuentan. «C&M» parte de la primera decisión de cada candidato, así que su cifra varía entre filas del mismo activo (calentamiento de 78 a 300 velas). Las filas en negrita incumplen alguna condición; **✗** marca la caída máxima que no es menor que la de comprar y mantener.

### Qué se concluye

- **Ningún candidato aguanta.** Celdas que cumplen las dos condiciones, de 8: `ichimoku` 4, `trend-vote-slow` 4, `trend-vote` 3, `trend-vote-fast` 3 y `sma-100` 2.
- **`sma-100` no se traslada.** Cumplía las 8 celdas en BTC y ETH y aquí solo cumple en SOL (2 celdas). Es el resultado que cabía esperar si su éxito en BTC y ETH se debía a la elección de datos y no a una propiedad general.
- **Resultado por activo.** SOL: los cinco candidatos cumplen en las dos comisiones, pero comprar y mantener cae un 96,3 % y los candidatos caen entre 72 % y 86 %: «menos malo» no es «protegido». XRP: ningún candidato cumple en ninguna celda (la caída máxima es mayor o parecida a la de comprar y mantener en casi todas y 2025 falla en todas las comisiones). LTC: solo `trend-vote-slow` cumple, en las dos comisiones; en el resto falla 2025 o la caída máxima. BNB: depende de la variante (`ichimoku` cumple en las dos comisiones; `trend-vote` y `trend-vote-fast` solo con 0,1 %; `sma-100` y `trend-vote-slow` no cumplen la caída máxima).
- **La caída máxima sigue siendo grande.** En las 40 celdas va del 68 % al 94 %. Que sea menor que la de comprar y mantener (cuando lo es) no la hace pequeña.
- **La rentabilidad no sigue un patrón.** En SOL todos ganan más que comprar y mantener salvo `sma-100`; en XRP `trend-vote`, `trend-vote-fast` y `sma-100` pierden dinero o ganan mucho menos; en LTC varios pierden un poco o ganan algo, pero comprar y mantener pierde entre el 27 % y el 78 %.
- **Duplicar la comisión** cambia algunos veredictos en el límite (por ejemplo `trend-vote` en BNB pasa de 74,3 % a 76,3 % de caída máxima frente al 76,1 % de comprar y mantener).

### Qué no se puede concluir

- **Los activos no son independientes de BTC y ETH** ni entre sí: el mercado cripto se mueve en bloque. Que XRP y LTC fallen no prueba que BTC y ETH fueran casualidad, ni al revés.
- **Error estándar alto** (Sharpe ± 0,34-0,43 según el activo) y entre 21 y 150 operaciones por celda: diferencias pequeñas no se distinguen del azar.
- **Un criterio estricto sobre ocho celdas** hace que un solo año (por ejemplo 2025 en XRP y LTC) decida el veredicto. Se aplicó tal cual se fijó.
- **SOL empieza en 2020-08** y su historial es corto y dominado por una gran subida; sus 10 celdas cumplen, comparadas con una caída de comprar y mantener del 96,3 %.
- **Spot y comisión simulada.** Sin deslizamiento ni otros costes reales. La tarifa real de la cuenta del usuario sigue sin confirmar.
- **No se calculó el Deflated Sharpe.** Las variantes de esta validación están en el [registro](registro-variantes.md).

### Siguiente paso

Ninguno de los cinco candidatos congelados queda respaldado por activos no vistos. Si se diseña una candidata nueva, debe partir de una hipótesis propia, con criterio escrito antes de ejecutar, y compararse contra los candidatos de esta tabla en estos mismos activos sin ajustar parámetros.

## Estrategias en un activo lateral (EUR, GBP y AUD contra USDT)

Resultado de la issue #55. Hasta aquí todo se probó en cripto, que tiene mucha tendencia. Aquí se ejecutan las estrategias existentes, sin tocar parámetros, en pares de divisas contra USDT de Binance spot, que apenas tienen tendencia: el cociente entre el desplazamiento neto y el recorrido total de los precios diarios es de 0,003 en EUR, 0,012 en GBP y 0,004 en AUD (0,038 en BTC), y la rentabilidad de comprar y mantener es de −2,3 %, −6,2 % y +2,0 % en todo el periodo. Los activos se eligieron mirando solo precios, antes de ejecutar ninguna estrategia; PAXG (oro) se descartó porque sube un 83 %.

| Activo | Rango | Velas | Volatilidad anual |
| --- | --- | --- | --- |
| EUR/USDT | 2020-01-03 → 2026-11-30 | 2.524 | 8,7 % |
| GBP/USDT | 2020-07-20 → 2023-12-29 | 1.258 | 12,2 % |
| AUD/USDT | 2020-08-07 → 2023-06-01 | 1.029 | 19,5 % |

Los datos se descargaron sin huecos de `data-api.binance.vision`, empezando en la primera vela de cada par (la fecha la da el error del descargador, como en #51). GBP y AUD acaban en 2023 porque esos pares dejaron de cotizar. Estrategias: `ichimoku` (9/26/52), `sma-cross` (10/30), `donchian` (20/10), `sma-100`, `trend-vote-fast`, `trend-vote`, `trend-vote-slow` y `rsi` (14, 30/70; la única de reversión). Solo largos, caja 10.000 USDT, comisión 0 %, 0,1 % y 0,2 % por lado.

**Hipótesis y criterio fijados antes de ejecutar** (cuerpo de la issue #55):

- **H1**: en un mercado lateral, cada estrategia de tendencia pierde dinero neto y rinde menos que comprar y mantener, en EUR/USDT con 0,1 %. Confirmada si las siete lo cumplen; refutada si alguna gana dinero y más que comprar y mantener.
- **H2**: `rsi` obtiene rentabilidad neta positiva y mayor que la de comprar y mantener con 0,1 % en EUR, GBP y AUD. Confirmada si cumple en los tres; refutada si falla en EUR; parcial si falla solo en una réplica.
- Con 0 % y 0,2 % se documenta, pero no puntúa.

**Comisión 0 % (referencia, no puntúa) por lado**

| Activo | Estrategia | Rentab. | C&M | Caída máx. | Caída máx. (C&M) | Sharpe (± error est.) | Oper. | Media por oper. | Coste medio por oper. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EUR/USDT | `ichimoku` | +5,0 % | +2,6 % | 11,8 % | 23,8 % | 0,15 (± 0,39) | 35 | +0,2 % | 0,00 % |
|  | `sma-cross` | −4,5 % | −1,7 % | 15,5 % | 23,8 % | −0,08 (± 0,38) | 48 | −0,1 % | 0,00 % |
|  | `donchian` | −6,8 % | −1,7 % | 16,1 % | 23,8 % | −0,17 (± 0,38) | 28 | −0,2 % | 0,00 % |
|  | `sma-100` | −1,6 % | +1,4 % | 12,7 % | 23,8 % | −0,01 (± 0,39) | 62 | −0,0 % | 0,00 % |
|  | `trend-vote-fast` | −7,5 % | −0,1 % | 20,4 % | 23,8 % | −0,15 (± 0,39) | 110 | −0,1 % | 0,00 % |
|  | `trend-vote` | −2,8 % | −4,3 % | 17,0 % | 23,8 % | −0,04 (± 0,40) | 72 | −0,0 % | 0,00 % |
|  | `trend-vote-slow` | +0,9 % | −7,0 % | 12,6 % | 23,8 % | 0,06 (± 0,41) | 51 | +0,0 % | 0,00 % |
|  | `rsi` | +4,3 % | −1,7 % | 19,6 % | 23,8 % | 0,13 (± 0,38) | 9 | +0,6 % | 0,00 % |
| GBP/USDT | `ichimoku` | −3,6 % | −8,7 % | 17,1 % | 27,9 % | −0,11 (± 0,56) | 16 | −0,2 % | 0,00 % |
|  | `sma-cross` | +1,6 % | −10,4 % | 14,9 % | 27,9 % | 0,10 (± 0,55) | 20 | +0,1 % | 0,00 % |
|  | `donchian` | −11,7 % | −9,1 % | 16,2 % | 27,9 % | −0,46 (± 0,54) | 16 | −0,8 % | 0,00 % |
|  | `sma-100` | −5,1 % | −8,8 % | 13,7 % | 27,9 % | −0,16 (± 0,56) | 26 | −0,2 % | 0,00 % |
|  | `trend-vote-fast` | −4,0 % | −10,2 % | 12,6 % | 27,9 % | −0,10 (± 0,57) | 47 | −0,1 % | 0,00 % |
|  | `trend-vote` | −7,1 % | −13,4 % | 11,8 % | 27,9 % | −0,25 (± 0,59) | 36 | −0,2 % | 0,00 % |
|  | `trend-vote-slow` | −16,4 % | −15,8 % | 20,2 % | 27,9 % | −0,69 (± 0,62) | 31 | −0,6 % | 0,00 % |
|  | `rsi` | +9,2 % | −9,2 % | 16,1 % | 27,9 % | 0,37 (± 0,54) | 5 | +1,9 % | 0,00 % |
| AUD/USDT | `ichimoku` | +1,3 % | +2,0 % | 13,8 % | 21,5 % | 0,12 (± 0,62) | 15 | +0,1 % | 0,00 % |
|  | `sma-cross` | +10,2 % | +1,1 % | 13,8 % | 21,5 % | 0,28 (± 0,60) | 19 | +0,6 % | 0,00 % |
|  | `donchian` | −8,7 % | +0,7 % | 19,5 % | 21,5 % | −0,10 (± 0,60) | 12 | −0,7 % | 0,00 % |
|  | `sma-100` | +1,4 % | +0,5 % | 14,6 % | 21,5 % | 0,12 (± 0,63) | 18 | +0,1 % | 0,00 % |
|  | `trend-vote-fast` | −7,2 % | −1,7 % | 18,2 % | 21,5 % | −0,07 (± 0,63) | 52 | −0,1 % | 0,00 % |
|  | `trend-vote` | −13,5 % | −7,5 % | 19,4 % | 21,5 % | −0,23 (± 0,66) | 41 | −0,3 % | 0,00 % |
|  | `trend-vote-slow` | −11,1 % | −6,2 % | 16,6 % | 20,0 % | −0,19 (± 0,71) | 30 | −0,4 % | 0,00 % |
|  | `rsi` | +18,1 % | +2,3 % | 14,8 % | 21,5 % | 0,63 (± 0,60) | 5 | +3,6 % | 0,00 % |

**Comisión 0,1 % por lado**

| Activo | Estrategia | Rentab. | C&M | Caída máx. | Caída máx. (C&M) | Sharpe (± error est.) | Oper. | Media por oper. | Coste medio por oper. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EUR/USDT | `ichimoku` | −2,1 % | +2,4 % | 14,1 % | 23,8 % | −0,03 (± 0,39) | 35 | −0,0 % | 0,20 % |
|  | `sma-cross` | −13,3 % | −1,9 % | 19,1 % | 23,8 % | −0,30 (± 0,38) | 48 | −0,3 % | 0,20 % |
|  | `donchian` | −11,8 % | −1,9 % | 17,2 % | 23,8 % | −0,33 (± 0,38) | 28 | −0,4 % | 0,20 % |
|  | `sma-100` | −13,1 % | +1,2 % | 20,9 % | 23,8 % | −0,33 (± 0,39) | 62 | −0,2 % | 0,20 % |
|  | `trend-vote-fast` | −25,7 % | −0,3 % | 33,3 % | 23,8 % | −0,65 (± 0,39) | 110 | −0,3 % | 0,20 % |
|  | `trend-vote` | −15,8 % | −4,5 % | 23,3 % | 23,8 % | −0,40 (± 0,40) | 72 | −0,2 % | 0,20 % |
|  | `trend-vote-slow` | −8,9 % | −7,2 % | 15,7 % | 23,8 % | −0,21 (± 0,41) | 51 | −0,2 % | 0,20 % |
|  | `rsi` | +2,5 % | −1,9 % | 19,7 % | 23,8 % | 0,09 (± 0,38) | 9 | +0,4 % | 0,20 % |
| GBP/USDT | `ichimoku` | −6,6 % | −8,8 % | 18,7 % | 27,9 % | −0,24 (± 0,56) | 16 | −0,4 % | 0,20 % |
|  | `sma-cross` | −2,4 % | −10,6 % | 16,2 % | 27,9 % | −0,04 (± 0,55) | 20 | −0,1 % | 0,20 % |
|  | `donchian` | −14,5 % | −9,3 % | 17,1 % | 27,9 % | −0,59 (± 0,54) | 16 | −0,9 % | 0,20 % |
|  | `sma-100` | −9,9 % | −9,0 % | 17,2 % | 27,9 % | −0,35 (± 0,56) | 26 | −0,4 % | 0,20 % |
|  | `trend-vote-fast` | −12,6 % | −10,4 % | 18,4 % | 27,9 % | −0,42 (± 0,57) | 47 | −0,3 % | 0,20 % |
|  | `trend-vote` | −13,6 % | −13,6 % | 16,5 % | 27,9 % | −0,53 (± 0,59) | 36 | −0,4 % | 0,20 % |
|  | `trend-vote-slow` | −21,5 % | −15,9 % | 24,6 % | 27,9 % | −0,95 (± 0,62) | 31 | −0,8 % | 0,20 % |
|  | `rsi` | +8,1 % | −9,4 % | 16,3 % | 27,9 % | 0,33 (± 0,54) | 5 | +1,7 % | 0,20 % |
| AUD/USDT | `ichimoku` | −1,7 % | +1,8 % | 14,8 % | 21,5 % | 0,05 (± 0,62) | 15 | −0,1 % | 0,20 % |
|  | `sma-cross` | +6,1 % | +0,9 % | 13,8 % | 21,5 % | 0,21 (± 0,60) | 19 | +0,3 % | 0,20 % |
|  | `donchian` | −10,9 % | +0,5 % | 21,1 % | 21,5 % | −0,15 (± 0,60) | 12 | −0,9 % | 0,20 % |
|  | `sma-100` | −2,2 % | +0,2 % | 17,2 % | 21,5 % | 0,04 (± 0,63) | 18 | −0,1 % | 0,20 % |
|  | `trend-vote-fast` | −16,4 % | −1,9 % | 25,4 % | 21,5 % | −0,29 (± 0,63) | 52 | −0,3 % | 0,20 % |
|  | `trend-vote` | −20,3 % | −7,7 % | 25,5 % | 21,5 % | −0,42 (± 0,66) | 41 | −0,5 % | 0,20 % |
|  | `trend-vote-slow` | −16,2 % | −6,4 % | 21,3 % | 20,0 % | −0,34 (± 0,71) | 30 | −0,6 % | 0,20 % |
|  | `rsi` | +16,9 % | +2,1 % | 14,8 % | 21,5 % | 0,59 (± 0,60) | 5 | +3,4 % | 0,20 % |

**Comisión 0,2 % por lado**

| Activo | Estrategia | Rentab. | C&M | Caída máx. | Caída máx. (C&M) | Sharpe (± error est.) | Oper. | Media por oper. | Coste medio por oper. |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| EUR/USDT | `ichimoku` | −8,8 % | +2,1 % | 18,0 % | 23,8 % | −0,21 (± 0,39) | 35 | −0,2 % | 0,40 % |
|  | `sma-cross` | −21,2 % | −2,1 % | 23,3 % | 23,8 % | −0,51 (± 0,38) | 48 | −0,5 % | 0,40 % |
|  | `donchian` | −16,6 % | −2,1 % | 20,9 % | 23,8 % | −0,48 (± 0,38) | 28 | −0,6 % | 0,40 % |
|  | `sma-100` | −23,3 % | +1,0 % | 29,4 % | 23,8 % | −0,64 (± 0,39) | 62 | −0,4 % | 0,40 % |
|  | `trend-vote-fast` | −40,4 % | −0,5 % | 45,7 % | 23,8 % | −1,14 (± 0,39) | 110 | −0,5 % | 0,40 % |
|  | `trend-vote` | −27,2 % | −4,7 % | 31,9 % | 23,8 % | −0,75 (± 0,40) | 72 | −0,4 % | 0,40 % |
|  | `trend-vote-slow` | −17,7 % | −7,3 % | 23,3 % | 23,8 % | −0,48 (± 0,41) | 51 | −0,4 % | 0,40 % |
|  | `rsi` | +0,6 % | −2,1 % | 19,8 % | 23,8 % | 0,05 (± 0,38) | 9 | +0,2 % | 0,40 % |
| GBP/USDT | `ichimoku` | −9,6 % | −9,0 % | 20,3 % | 27,9 % | −0,36 (± 0,56) | 16 | −0,6 % | 0,40 % |
|  | `sma-cross` | −6,2 % | −10,7 % | 17,5 % | 27,9 % | −0,18 (± 0,55) | 20 | −0,3 % | 0,40 % |
|  | `donchian` | −17,2 % | −9,5 % | 18,8 % | 27,9 % | −0,72 (± 0,54) | 16 | −1,1 % | 0,40 % |
|  | `sma-100` | −14,5 % | −9,2 % | 20,6 % | 27,9 % | −0,54 (± 0,56) | 26 | −0,6 % | 0,40 % |
|  | `trend-vote-fast` | −20,5 % | −10,6 % | 25,6 % | 27,9 % | −0,75 (± 0,57) | 47 | −0,5 % | 0,40 % |
|  | `trend-vote` | −19,6 % | −13,8 % | 22,0 % | 27,9 % | −0,81 (± 0,59) | 36 | −0,6 % | 0,40 % |
|  | `trend-vote-slow` | −26,2 % | −16,1 % | 28,8 % | 27,9 % | −1,20 (± 0,62) | 31 | −1,0 % | 0,40 % |
|  | `rsi` | +7,0 % | −9,6 % | 16,6 % | 27,9 % | 0,30 (± 0,54) | 5 | +1,5 % | 0,40 % |
| AUD/USDT | `ichimoku` | −4,6 % | +1,6 % | 16,7 % | 21,5 % | −0,01 (± 0,62) | 15 | −0,3 % | 0,40 % |
|  | `sma-cross` | +2,1 % | +0,7 % | 13,9 % | 21,5 % | 0,13 (± 0,60) | 19 | +0,1 % | 0,40 % |
|  | `donchian` | −13,0 % | +0,3 % | 22,6 % | 21,5 % | −0,20 (± 0,60) | 12 | −1,1 % | 0,40 % |
|  | `sma-100` | −5,7 % | +0,1 % | 19,6 % | 21,5 % | −0,04 (± 0,63) | 18 | −0,3 % | 0,40 % |
|  | `trend-vote-fast` | −24,7 % | −2,1 % | 32,6 % | 21,5 % | −0,51 (± 0,63) | 52 | −0,5 % | 0,40 % |
|  | `trend-vote` | −26,6 % | −7,9 % | 31,2 % | 21,5 % | −0,60 (± 0,66) | 41 | −0,7 % | 0,40 % |
|  | `trend-vote-slow` | −21,1 % | −6,6 % | 25,8 % | 20,0 % | −0,49 (± 0,71) | 30 | −0,8 % | 0,40 % |
|  | `rsi` | +15,8 % | +1,9 % | 14,8 % | 21,5 % | 0,56 (± 0,60) | 5 | +3,2 % | 0,41 % |

### Qué se concluye

- **H1: confirmada.** En EUR/USDT con 0,1 %, las siete estrategias de tendencia pierden dinero y rinden menos que comprar y mantener: de −2,2 % (`ichimoku`) a −25,7 % (`trend-vote-fast`), frente a una referencia de entre −7,2 % y +2,4 %.
- **Las comisiones explican gran parte.** Con comisión 0 %, `ichimoku` (+4,9 %) y `trend-vote-slow` (+0,9 %) ganan en EUR; con 0,1 % ambas pierden. Las estrategias de tendencia hacen entre 28 y 110 operaciones en EUR, cada una con un coste de ida y vuelta de unos 0,20 % sobre movimientos diarios medios de 0,32 %. Con comisión 0, los falsos cruces ya restan (por ejemplo `trend-vote-fast`: −7,5 % frente a −0,1 %), pero el golpe grande lo dan los costes.
- **H1 solo puntúa en EUR, y en las réplicas no es uniforme.** En AUD con 0,1 %, `sma-cross` gana un +6,1 % frente a +0,9 % de comprar y mantener, y en GBP `sma-cross` e `ichimoku` pierden menos que comprar y mantener. H1 cumple el criterio fijado (que solo mira EUR) pero no se puede decir que «ninguna tendencia funciona en un lateral».
- **H2: confirmada según el criterio fijado.** `rsi` con 0,1 % gana +2,5 % en EUR (frente a −1,9 %), +8,1 % en GBP (−9,4 %) y +16,9 % en AUD (+2,1 %). Con 0,2 % sigue positivo en los tres (+0,6 %, +7,0 %, +15,8 %). Es la única estrategia de las ocho que gana dinero neto en los tres activos con 0,1 %. La media por operación (+0,41 %, +1,69 %, +3,37 %) supera el coste de 0,20 %.
- **La caída máxima de `rsi` es menor que la de comprar y mantener** en los tres activos (19,7 % frente a 23,8 % en EUR; 16,3 % frente a 27,9 % en GBP; 14,8 % frente a 21,5 % en AUD), aunque sigue siendo alta para un activo de 9-20 % de volatilidad anual.

### Qué no se puede concluir

- **Muy pocas operaciones en `rsi`:** 9 en EUR (casi 7 años) y 5 en GBP y AUD. El Sharpe es 0,09, 0,33 y 0,59 con un error estándar de 0,38, 0,54 y 0,60, así que **no se distingue de cero**. Las ganancias de GBP y AUD dependen de una o dos operaciones. En EUR el +2,5 % en casi 7 años equivale a ≈ 0,35 % anual: apenas supera a mantener dinero parado.
- **Un par de divisas contra una stablecoin no es cripto.** No dice nada sobre cómo se comportaría `rsi` en BTC o ETH, ni sobre si un mercado lateral cripto se puede reconocer de antemano (aquí se eligió por la naturaleza del activo, no por una señal).
- **Solo largos, sin deslizamiento y con la comisión del 0,1 % como supuesto.** La comisión real de estos pares en la cuenta del usuario no se ha confirmado. Un precio de EUR/USDT con spreads reales podría cambiar el resultado de las estrategias que operan mucho.
- **Los parámetros de `rsi` (14, 30/70) vienen de la convención** y no se ajustaron; aun así, esta es una prueba más sobre datos ya vistos como series de precios y entra en el [registro](registro-variantes.md).

### Siguiente paso

H2 se confirma de forma débil: la reversión es la única familia que gana en estos activos, pero con 5-9 operaciones por celda. Antes de construir Bollinger (#28) conviene decidir si lo que interesa es la reversión en pares de divisas (donde ya hay una señal débil) o en cripto (donde no hay un criterio para reconocer un lateral de antemano).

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
