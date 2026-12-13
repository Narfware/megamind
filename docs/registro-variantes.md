# Registro de variantes probadas

Cuántas variantes de estrategia se han probado y sobre qué datos. Sin esta cuenta no se puede descontar la búsqueda (pruebas múltiples; `docs/investigacion-tendencia-volatilidad.md`, secciones 2.3 y 2.4): un resultado favorable entre muchas variantes vale mucho menos que uno entre pocas.

Se reconstruyó el 2026-12-12 a partir de la épica [#1](https://github.com/Narfware/megamind/issues/1), las issues y sus comentarios, `docs/backtesting.md` y `git log`. Solo se citan resultados escritos en esas fuentes. Lo que no se pudo reconstruir con certeza va marcado **aproximado**, con lo que falta.

## Qué es una variante

Una **variante** es una combinación distinta de:

- estrategia con sus parámetros (`ichimoku` 9/26/52, `sma-cross` 10/30, `rsi` 14 con 30/70, `donchian` 20/10, `sma-100`, `trend-vote-fast`, `trend-vote`, `trend-vote-slow`);
- filtros y gestión (stop fijo, trailing ATR ×K, filtro ADX, tamaño de posición);
- lado (solo largos, o cortos con una financiación dada);
- marco temporal (1h, 4h, 1d).

**No multiplican la cuenta** el activo, el tramo ni la comisión. Son el mismo experimento sobre otros datos o con otro coste, no otra idea. Comprar y mantener tampoco cuenta: es el benchmark.

Se da también el número de **ejecuciones**: cada celda activo × tramo × comisión de cada variante. Una variante tiene varias ejecuciones.

Por qué esta unidad: lo que se descuenta en pruebas múltiples es cuántas ideas se han mirado hasta elegir una. Cambiar de comisión o de tramo no es una idea nueva. Cambiar un parámetro, añadir un filtro o abrir cortos sí.

## Registro

Estado: **documentada** (la ejecución de esa celda, activo y tramo, tiene cifra o resultado explícito en un doc o en una issue; si solo hay cifra en algunos tramos, se dice) o **aproximado** (se deduce o se sabe que se hizo, pero no hay cifra o resultado explícito de esa celda, o faltan parámetros). Caja 10.000 USDT: declarada para Ichimoku (#29, #30) y para #43; para las estrategias secundarias de #30 no consta. Todas las ejecuciones son spot de Binance, ejecución a la apertura siguiente.

Tramos diarios: **BTC-A** = BTC 2017-09 → 2020-02, **BTC-B** = BTC 2020-03 → 2026-11, **ETH-A** = ETH 2017-09 → 2020-02, **ETH-B** = ETH 2020-03 → 2026-11.

### Estrategias con resultado documentado (1d)

| Id | Estrategia y variante | Lado | Marco | Activo y tramo | Comisión | Estado | Resultado | Fuente |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| V01 | `ichimoku` clásico (9/26/52), sin ADX ni trailing | Largos | 1d | BTC-A, BTC-B, ETH-A, ETH-B | 0,1 % | Documentada | Confirmada en tres tramos; no en ETH-A por 2019 (−8,6 % frente a −1,7 % de comprar y mantener). | [#29](https://github.com/Narfware/megamind/issues/29), [Validación de Ichimoku](backtesting.md#validación-de-ichimoku-diario-btc-y-eth) (2026-12-10) |
| V01 | Igual | Largos | 1d | BTC-A, BTC-B, ETH-A, ETH-B | 0,2 % | Documentada | Misma conclusión: ETH-A falla por 2019 (−9,5 % frente a −1,7 %). | [#43](https://github.com/Narfware/megamind/issues/43), [Validación multi-horizonte](backtesting.md#validación-de-la-tendencia-multi-horizonte-btc-y-eth-diario) (2026-12-12) |
| V02 | `ichimoku` con `--short`, financiación 0,0003 por vela | Largos y cortos | 1d | BTC-A, BTC-B, ETH-A, ETH-B | 0,1 % | Documentada | Los cortos no aportan: fallan la condición 1 en tres tramos y la 2 en todos los evaluados. | [#30](https://github.com/Narfware/megamind/issues/30), comentario de resultado (2026-12-11) |
| V03 | `ichimoku` con `--short`, financiación 0 | Largos y cortos | 1d | BTC-A, BTC-B, ETH-A, ETH-B | 0,1 % | Documentada | Misma conclusión; la condición 1 falla en BTC-A, BTC-B y ETH-B. ETH-A **aproximado**: #30 no dice su resultado con financiación 0. | [#30](https://github.com/Narfware/megamind/issues/30) |
| V04 | `sma-cross` 10/30 | Largos | 1d | BTC-B y ETH-B | No declarada | Documentada en ETH-B; BTC-B aproximado | ETH-B: +1.458 %. Dato secundario de #30. | [#30](https://github.com/Narfware/megamind/issues/30) |
| V05 | `sma-cross` 10/30 con `--short`, financiación 0,0003 | Largos y cortos | 1d | BTC-B y ETH-B | No declarada | Documentada en ETH-B; BTC-B aproximado | Los cortos empeoran: ETH-B +1.458 % → +155 %. | [#30](https://github.com/Narfware/megamind/issues/30) |
| V06 | `donchian` 20/10 | Largos | 1d | BTC-B y ETH-B | No declarada | Documentada en BTC-B; ETH-B aproximado | BTC-B: +682 %. Dato secundario de #30. | [#30](https://github.com/Narfware/megamind/issues/30) |
| V07 | `donchian` 20/10 con `--short`, financiación 0,0003 | Largos y cortos | 1d | BTC-B y ETH-B | No declarada | Documentada en BTC-B; ETH-B aproximado | Los cortos empeoran: BTC-B +682 % → +135 %. | [#30](https://github.com/Narfware/megamind/issues/30) |
| V08 | `rsi` 14 con 30/70 | Largos | 1d | BTC-B y ETH-B | No declarada | **Aproximado** | Sin cifra propia. Se deduce de #30, que compara «con cortos» contra el largo solo; ver «Qué falta». | [#30](https://github.com/Narfware/megamind/issues/30) |
| V09 | `rsi` 14 con 30/70 con `--short`, financiación 0,0003 | Largos y cortos | 1d | BTC-B y ETH-B | No declarada | Documentada | Termina en −100 % en BTC y en ETH: abre cortos en sobrecompra y la garantía se liquida. | [#30](https://github.com/Narfware/megamind/issues/30) |
| V10 | `sma-100` (cierre contra media de 100) | Largos | 1d | BTC-A, BTC-B, ETH-A, ETH-B | 0,1 % y 0,2 % | Documentada | Cumple las condiciones 1 y 2 en las 8 celdas (control del criterio de #43). | [#43](https://github.com/Narfware/megamind/issues/43), [Validación multi-horizonte](backtesting.md#validación-de-la-tendencia-multi-horizonte-btc-y-eth-diario) |
| V11 | `trend-vote-fast` (horizontes 10/30/60/120) | Largos | 1d | BTC-A, BTC-B, ETH-A, ETH-B | 0,1 % y 0,2 % | Documentada | Cumple las dos condiciones en las 8 celdas, pero se ve después de mirar las tres variantes; no se presenta como ganadora. | [#43](https://github.com/Narfware/megamind/issues/43), [Validación multi-horizonte](backtesting.md#validación-de-la-tendencia-multi-horizonte-btc-y-eth-diario) |
| V12 | `trend-vote` (20/50/100/200) | Largos | 1d | BTC-A, BTC-B, ETH-A, ETH-B | 0,1 % y 0,2 % | Documentada | Falla en BTC 2025 (−10,6 % frente a −6,3 % con 0,1 %; −13,6 % con 0,2 %). | [#43](https://github.com/Narfware/megamind/issues/43), [Validación multi-horizonte](backtesting.md#validación-de-la-tendencia-multi-horizonte-btc-y-eth-diario) |
| V13 | `trend-vote-slow` (30/75/150/300) | Largos | 1d | BTC-A, BTC-B, ETH-A, ETH-B | 0,1 % y 0,2 % | Documentada | Falla en BTC 2025 (−7,7 % frente a −6,3 %) y en ETH 2019 (−27,8 % frente a −1,7 %), con las dos comisiones. | [#43](https://github.com/Narfware/megamind/issues/43), [Validación multi-horizonte](backtesting.md#validación-de-la-tendencia-multi-horizonte-btc-y-eth-diario) |
| V01, V10 a V13 | Los mismos cinco candidatos congelados, sin tocar parámetros | Largos | 1d | BNB, SOL, XRP y LTC (historia completa hasta 2026-11-30) | 0,1 % y 0,2 % | Documentada | Ninguno cumple las dos condiciones en las 8 celdas: `ichimoku` 4, `trend-vote-slow` 4, `trend-vote` 3, `trend-vote-fast` 3, `sma-100` 2. | [#51](https://github.com/Narfware/megamind/issues/51), [Validación en activos no vistos](backtesting.md#validación-de-los-candidatos-congelados-en-activos-no-vistos-bnb-sol-xrp-y-ltc) |
| V01, V04, V06, V08, V10 a V13 | Las ocho estrategias existentes (`ichimoku`, `sma-cross`, `donchian`, `rsi`, `sma-100` y las tres `trend-vote`), sin tocar parámetros | Largos | 1d | EUR/USDT, GBP/USDT y AUD/USDT (activos laterales) | 0 %, 0,1 % y 0,2 % | Documentada | H1 (tendencia pierde en EUR con 0,1 %) confirmada; H2 (`rsi` gana en los tres con 0,1 %) confirmada según el criterio, con 5-9 operaciones por celda. | [#55](https://github.com/Narfware/megamind/issues/55), [Estrategias en un activo lateral](backtesting.md#estrategias-en-un-activo-lateral-eur-gbp-y-aud-contra-usdt) |

Resultado de la familia `trend-vote` (V11 a V13) con el criterio fijado en #43: **no confirmada**. Los controles V01 y V10 se ejecutaron en las mismas 8 celdas que las tres variantes.

### Filtros, gestión y marcos distintos de 1d (aproximado)

De estas pruebas hay referencias en la épica y en las issues, pero no tablas ni cifras completas.

| Id | Estrategia y variante | Marco | Activo y tramo | Comisión | Estado | Lo que dicen las fuentes | Qué falta | Fuente |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A01 | `ichimoku`, `sma-cross`, `rsi`, `donchian` base | 4h | BTC, dos tramos de 4h del protocolo: 2023-12 → 2026-11 y 2020-03 → 2023-11 | 0,1 % (la de partida de la épica) | **Aproximado** | El protocolo fija esos dos tramos de 4h «ya descargados». Comprar y mantener tuvo una caída máxima del 77 % en 2020-2023 y del 55 % en 2023-2026. | Rentabilidad y caída máxima de cada estrategia, y cuáles se ejecutaron en cada tramo. | [#1](https://github.com/Narfware/megamind/issues/1), protocolo de evaluación |
| A02 | Las mismas cuatro estrategias con **stop fijo** (`--stop-loss`) | 4h | BTC (tramo no documentado) | No declarada | **Aproximado** | «El stop fijo de #6 empeoró las cuatro estrategias en 4h (de −8 % a −24 %)». | El valor del stop, el tramo y a qué magnitud se refiere el −8 % a −24 %. | [#19](https://github.com/Narfware/megamind/issues/19) |
| A03 | Estrategias de tendencia en 1h | 1h | BTC (tramo no documentado) | 0,1 % (la de partida) | **Aproximado** | «En 1h las comisiones se comen el resultado». | Qué estrategias, qué tramo y cifras. | [#1](https://github.com/Narfware/megamind/issues/1) |
| A04 | `ichimoku`, `sma-cross`, `rsi`, `donchian` base | 1d | BTC-B | No declarada | **Aproximado** | Ichimoku es «la única positiva en 6 de 7 años y en los dos años bajistas recientes», con 26 operaciones; «se eligió entre varias estrategias y variantes probadas sobre los mismos datos». | Las cifras de las otras estrategias y cuántas «variantes» fueron. | [#29](https://github.com/Narfware/megamind/issues/29) |
| A05 | Operaciones de las estrategias de tendencia | 4h (se supone) | BTC | No declarada | **Aproximado** | «Ganan solo el 24-34 % de las operaciones»; Ichimoku: el 30 % duran un día o menos; devuelven de media un 4-5 % del máximo antes de salir. | Qué ejecución produjo esas cifras. Es un análisis de operaciones, no una variante nueva; no suma a la cuenta. | [#19](https://github.com/Narfware/megamind/issues/19), [#20](https://github.com/Narfware/megamind/issues/20) |
| A06 | Filtro de régimen ADX (`--adx-min 25`, `--adx-period 14`) | No documentado | No documentado | No documentado | **Aproximado** | Implementado. `docs/investigacion-estrategias.md` (sección 6) dice «sin resultado documentado». `docs/investigacion-tendencia-volatilidad.md` (2.3) lo cuenta entre lo probado. | Si se ejecutó, con qué umbral, en qué estrategias, marco y tramo. Los barridos hechos en conversación no están escritos. | [#20](https://github.com/Narfware/megamind/issues/20) |
| A07 | Stop dinámico por ATR (`--trailing-atr` ×K, `--atr-period 14`) | No documentado | No documentado | No documentado | **Aproximado** | Implementado con ×3 «como punto de partida». `docs/investigacion-estrategias.md` (sección 6) dice «sin resultado documentado». | Los multiplicadores K probados, estrategias, marco y tramo. Los barridos de K no están escritos. | [#19](https://github.com/Narfware/megamind/issues/19) |
| A08 | Tamaño de posición (`--position-size`) y valores de `--stop-loss` | No documentado | No documentado | No documentado | **Aproximado** | #6 deja como pregunta abierta «valores de stop y tamaño razonables para BTC/USDT en 1h y 4h». `docs/investigacion-tendencia-volatilidad.md` (2.3) cita «variantes de `--stop-loss`». | Cuántos valores y con qué estrategia. | [#6](https://github.com/Narfware/megamind/issues/6) |

### Lo que no cuenta

- **Comprar y mantener.** Es el benchmark de cada ejecución, no una variante.
- **Datos sintéticos.** La matriz de escenarios y el CSV de regresión de [#27](https://github.com/Narfware/megamind/issues/27) (PR #34), y los valores de regresión de `sma-100` y `trend-vote*` ([#40](https://github.com/Narfware/megamind/issues/40), [#39](https://github.com/Narfware/megamind/issues/39)), prueban el código. `docs/backtesting.md` prohíbe sacar conclusiones de ellos.
- **Las herramientas.** `--split`, `--from/--to` y `--by-year` no son variantes: reparten los mismos datos.

### Qué falta para cerrar lo aproximado

- **Criterio de «documentada».** Cuenta la celda (activo y tramo) con cifra o resultado explícito. De #30 solo constan las cifras de V04 y V05 en ETH-B, de V06 y V07 en BTC-B y el −100 % de V09 en BTC y ETH. Las otras celdas de V04 a V07 se deducen de «con cortos empeoran todas» y van como aproximadas.
- **V03 en ETH-A.** #30 solo enumera los tramos donde falla la condición 1 con financiación 0 (BTC-A, BTC-B y ETH-B). Que ETH-A se ejecutó se infiere.
- **V08 (`rsi` largo en 1d).** #30 solo cita las cifras de largo de `donchian` (BTC-B) y `sma-cross` (ETH-B). Que el largo de `rsi` se ejecutó se deduce de que #30 compara «con cortos» contra «largo solo», pero no hay cifra.
- **Comisión de #30 en las estrategias secundarias.** El comentario de criterio fija 0,1 % solo para Ichimoku. No se dice la de `sma-cross`, `donchian` y `rsi`.
- **A01 a A04.** Las ejecuciones de 1h y 4h no están en `docs/backtesting.md` ni en ninguna issue con cifras. Solo se conservan las frases citadas.
- **A06 a A08.** No hay rastro escrito de los barridos de ADX, ATR y stop fijo. Si se rehacen, se registran aquí con sus cifras.

## Cuenta

### Variantes

| Marco | Variantes documentadas | Variantes aproximadas | Total |
| --- | --- | --- | --- |
| 1d, BTC y ETH | 12 (V01 a V07, V09 a V13) | 1 (V08) | 13 |
| 4h, BTC | 0 | 8 como mínimo (A01: 4 estrategias; A02: las mismas 4 con stop fijo) | ≥ 8 |
| 1h, BTC | 0 | sin cuenta (A03) | sin cuenta |
| Sin marco o tramo documentado (ADX, ATR, tamaño, otros valores de stop) | 0 | sin cuenta (A06 a A08) | sin cuenta |

- **Sobre BTC y ETH diario: 12 variantes documentadas, 13 con la aproximada.** Son 7 en largo (V01, V04, V06, V10 a V13) y 5 con cortos (V02, V03, V05, V07, V09). La aproximada es V08 (`rsi` en largo). Las 8 estrategias parametrizadas son `ichimoku`, `sma-cross`, `rsi`, `donchian`, `sma-100` y las tres `trend-vote`.
- **Total de variantes: al menos 21 (13 en 1d y 8 en 4h) más las no cuantificables.** Es una cota inferior. Las pruebas de 1h, ADX, ATR, tamaño y los valores de stop fijo no se pueden contar. El número real es mayor.
- **Con cuántas se eligió Ichimoku diario.** #29 dice que se eligió «entre varias estrategias, variantes y timeframes probados sobre BTC 2020-2026». Esa cuenta no se puede reconstruir y es la que importa para descontar su resultado en BTC-B.

### Ejecuciones

| Origen | Ejecuciones | Estado |
| --- | --- | --- |
| #29: V01 con 0,1 % en 4 tramos | 4 | Documentada |
| #30: V02 en 4 tramos y V03 en BTC-A, BTC-B y ETH-B | 7 | Documentada |
| #30: V04 y V05 en ETH-B, V06 y V07 en BTC-B, V09 en BTC-B y ETH-B | 6 | Documentada |
| #43: 5 estrategias (V01, V10 a V13) × 2 comisiones × 4 tramos | 40 | Documentada (cuatro repiten las de #29) |
| #51: 5 candidatos (V01, V10 a V13) × 2 comisiones × 4 activos no vistos | 40 | Documentada |
| #55: 8 estrategias (V01, V04, V06, V08, V10 a V13) × 3 comisiones × 3 activos laterales | 72 | Documentada |
| **Total documentado** | **169** (**165** configuraciones distintas) | |
| #30: V04 y V05 en BTC-B, V06 y V07 en ETH-B, V08 en BTC-B y ETH-B | 6 | Aproximado (se deducen de «con cortos empeoran todas» y de comparar contra el largo solo) |
| #30: V03 en ETH-A | 1 | Aproximado (inferida) |
| A01 a A04 (4h y 1h) | ≥ 8 | Aproximado |

Las ejecuciones de V01 con 0,1 % en #29 y en #43 son la misma configuración; sus cifras difieren en décimas (por ejemplo, ETH-A: +106,4 % en `docs/backtesting.md` (sección de #29) y +106,3 % en la de #43). Se cuentan dos veces como ejecuciones y una como configuración.

No se calculó el Deflated Sharpe: sus fórmulas aún no están contrastadas con el original (`docs/investigacion-tendencia-volatilidad.md`, sección 2.3). Con este registro ya se puede fijar N cuando se haga, pero N bruto sobreestima la búsqueda efectiva porque las variantes están muy correlacionadas (misma tendencia, mismos datos).

## Regla de actualización

Cada experimento nuevo añade sus filas aquí **en la misma PR** que lo documenta:

1. Una fila por variante (estrategia + parámetros + filtros + lado + marco temporal), con activo y tramo, comisión, estado, resultado en una frase y enlace a la issue o sección de `docs/backtesting.md`.
2. Si se ejecutó algo sin documentar sus cifras, se añade igualmente la fila como **aproximado** y se dice qué falta.
3. Se actualizan las tablas de «Cuenta»: variantes por marco y ejecuciones.
4. Se registran también las variantes que salieron mal o que no se eligieron. Solo contar las ganadoras sería lo que este registro quiere evitar.
