# Investigación: fundamentos para diseñar estrategias

Consultado el **2026-12-11**. Objetivo: entender qué hace cada familia de estrategias, para qué sirve y qué dice la evidencia, para decidir qué diseñar en megamind.

## Aviso de alcance (leer primero)

Este documento se escribió en un entorno cuyo proxy **bloquea casi todo internet**. Solo se pudieron abrir y leer:

- La documentación oficial de la API spot de Binance publicada en GitHub (`raw.githubusercontent.com/binance/binance-spot-api-docs`): `rest-api.md`, `faqs/market_data_only.md`, `faqs/commission_faq.md`, `testnet/general-info.md`, `testnet/CHANGELOG.md`.
- Respuestas reales de `data-api.binance.vision` (observadas con `curl`, no es documentación sino medición).
- Los documentos del propio repo (`docs/backtesting.md`, `docs/architecture.md`).

**Ningún artículo académico se pudo abrir** (arXiv, SSRN, NBER, EconPapers, editoriales: todos bloqueados). Lo que sé de los papers viene de la herramienta de búsqueda web, que devuelve **resúmenes generados y metadatos**, no el texto. Por la regla del proyecto, eso **no es respaldo**: sirve para confirmar que el paper existe y cómo se cita, y todo su contenido queda como **No verificado** hasta que alguien lo lea. Lo mismo vale para tarifas, financiación y contratos de plata de Binance: su documentación oficial (`binance.com`, `developers.binance.com`) está bloqueada.

Niveles usados: **Sólida** (varios estudios revisados por pares o dato oficial primario que he leído), **Convención** (definición o práctica habitual, sin prueba empírica de que funcione) y **No verificado**. Como no pude leer ningún paper, **ninguna afirmación empírica de este documento es «Sólida»**; solo lo es lo que sale de la documentación oficial de Binance leída.

## Resumen ejecutivo

1. **No hay evidencia leída por mí de que ninguna familia bata a comprar y mantener después de costes en cripto.** Los resultados que cito sobre papers son No verificado (solo resumen de buscador).
2. Los papers que existen (confirmado solo su registro bibliográfico) apuntan, según sus resúmenes, a: tendencia/momentum de series temporales con evidencia amplia en futuros (Moskowitz-Ooi-Pedersen 2012; Hurst-Ooi-Pedersen 2017), reglas técnicas con resultados mixtos y problemas metodológicos de data snooping (Park-Irwin 2007), y alguna evidencia en cripto (Hudson-Urquhart 2021; Gerritsen et al. 2020) con muestras cortas. Todo No verificado.
3. Ichimoku: la literatura que aparece en búsqueda es escasa y mixta (acciones y divisas, no cripto). No verificado.
4. Dato propio del repo (resultado de nuestro backtest, no de una fuente externa): Ichimoku diario en BTC/ETH limitó la caída máxima frente a comprar y mantener en los cuatro tramos, pero quedó **no confirmada** en ETH 2017-2020 y renuncia a mucha subida; la propia `docs/backtesting.md` avisa de que se eligió entre varias variantes.
5. Ventanas cortas: el coste por operación manda. Con la comisión de partida del backtest (0,1 % por lado, 0,2 % ida y vuelta) el edge medio por operación debe superar ese coste más deslizamiento. Es aritmética, no evidencia empírica.
6. Validación: el riesgo principal del proyecto es probar muchas variantes sobre BTC 2020-2026 y quedarse con la mejor. Existen herramientas (PBO, Deflated Sharpe, Reality Check, SPA) cuya **existencia** está confirmada; su detalle no.
7. Binance (Sólida, doc oficial leída): `data-api.binance.vision` solo sirve datos de mercado públicos sin clave; `klines` devuelve como máximo 1000 velas y pesa 2; el testnet spot se reinicia aproximadamente una vez al mes sin aviso y sus saldos son virtuales.
8. Binance (No verificado): tarifa spot estándar 0,1 % maker/taker con descuento del 25 % pagando en BNB; funding de perpetuos cada 8 h por defecto con tope por contrato; existen perpetuos XAGUSDT y XAUUSDT desde enero de 2026. Todo visto solo en resultados de búsqueda, no en la fuente oficial.
9. Recomendación principal: antes de diseñar más estrategias, **registrar el número de variantes probadas**, fijar una partición que no se toque y medir con costes realistas; ver «Implicaciones para megamind».

## 1. Familias de estrategias

Los autores originales y los parámetros típicos de abajo vienen de **conocimiento general, no de fuentes abiertas en esta sesión**: nivel **Convención** para la definición y **No verificado** para cualquier afirmación sobre dónde funciona o falla. Los regímenes son hipótesis de diseño, no resultados.

| Familia | Qué explota | Parámetros típicos (autor) | Funciona en (hipótesis) | Falla en (hipótesis) | Riesgos |
| --- | --- | --- | --- | --- | --- |
| Cruce de medias móviles | Persistencia de la dirección del precio | 50/200 días son un uso habitual; no hay un autor único | Tendencias largas | Lateral: muchas señales falsas («latigazos») | Retraso, costes por rotación |
| Canales de Donchian | Ruptura del máximo/mínimo de N velas | 20 y 55 días (reglas de los «Turtles», atribuidas a Richard Donchian y al sistema de los Turtles) | Tendencias con rupturas limpias | Lateral, rupturas falsas | Entradas tardías, caídas amplias |
| Ichimoku | Sistema compuesto (nube, líneas Tenkan/Kijun) | 9/26/52 (Goichi Hosoda) | Tendencias | Lateral | Sin garantía de que los parámetros clásicos sirvan en cripto 24/7 (No verificado) |
| RSI | Reversión tras movimientos extremos | 14, umbrales 30/70 (J. Welles Wilder, 1978) | Rangos | Tendencias fuertes (sobrecompra que sigue subiendo) | Comprar caídas que continúan |
| Bandas de Bollinger | Reversión a la media o ruptura según uso | 20 periodos, 2 desviaciones (John Bollinger) | Rangos | Tendencias | Igual que RSI |
| Momentum de series temporales | Un activo con retorno pasado positivo tiende a seguir | Ventana de 1 a 12 meses (Moskowitz, Ooi, Pedersen 2012, según su resumen) | Mercados con tendencias persistentes | Giros bruscos | Caídas largas, cambios de régimen |
| Momentum transversal | Los ganadores relativos superan a los perdedores | 3-12 meses de formación (Jegadeesh y Titman 1993, según su resumen) | Universo amplio de activos | Reversiones de mercado | Con solo BTC y ETH no hay universo: casi no aplica |
| Ruptura de volatilidad | Expansión de volatilidad tras compresión | Variable, sin estándar | Arranques de tendencia | Lateral | Muchas señales falsas |
| Filtro de régimen (ADX) | Operar tendencia solo cuando existe | ADX 14, umbral 25 (Wilder, 1978) | Evita parte del lateral | Retraso al detectar el inicio de la tendencia | Umbral ajustable = riesgo de sobreajuste |
| Stop por ATR / «chandelier» | Salida proporcional a la volatilidad | ATR 14 (Wilder), múltiplo 3 es un uso habitual; «chandelier exit» es de Chuck LeBeau | Cortar pérdidas sin depender de un % fijo | Mercados con huecos | Stops demasiado cerca = salidas por ruido |
| Volatility targeting | Mantener riesgo constante escalando la posición | Volatilidad objetivo y ventana de estimación | Reduce exposición en turbulencia | Volatilidad que sube de golpe | Moreira y Muir (2017) existe; un replicador reportó resultados mixtos (solo resumen de búsqueda) |
| Criterio de Kelly | Fracción óptima a apostar con edge conocido (J. L. Kelly, 1956) | Se usa Kelly fraccionado en la práctica | Con edge y varianza bien estimados | Edge sobreestimado: el exceso de apuesta destruye capital | Muy sensible al error de estimación |
| Posiciones cortas | Beneficiarse de caídas | 1x en nuestro backtest | Mercados bajistas | Subidas bruscas, coste de préstamo/funding | Pérdida teóricamente ilimitada; en nuestro simulador acotada a 1x |

## 2. Evidencia empírica

**Todo lo de esta sección es No verificado**: se basa en resúmenes devueltos por un buscador, no en la lectura de los papers. Los registros bibliográficos sí aparecieron en varios resultados, así que los papers existen con la cita dada.

| Estudio | Qué dice su resumen (según buscador) | Limitaciones que se deducen o que el propio resumen menciona |
| --- | --- | --- |
| Brock, Lakonishok, LeBaron (1992), *Journal of Finance* 47(5), 1731-1764 | Cruces de medias y rupturas de rango en el Dow Jones 1897-1986; las señales de compra rinden más que las de venta; se rechazan cuatro modelos nulos (paseo aleatorio, AR(1), GARCH-M, EGARCH) con bootstrap | Un solo índice, siglo anterior; no se evaluó coste de forma moderna en lo que vi; trabajos posteriores atribuyen parte al data snooping (afirmación de Park-Irwin, abajo) |
| Park e Irwin (2007), *Journal of Economic Surveys* 21(4), 786-826 | Revisión de estudios: 56 de 95 «modernos» con resultados positivos, 20 negativos, 19 mixtos; las reglas habrían dado beneficios en varios mercados «al menos hasta principios de los 90» | Los autores señalan data snooping, selección ex post de reglas y dificultad para estimar riesgo y costes |
| Moskowitz, Ooi, Pedersen (2012), *J. Financial Economics* 104(2), 228-250 | 58 futuros líquidos; persistencia de retornos de 1 a 12 meses y reversión posterior; rendimiento anómalo de una cartera diversificada | Futuros tradicionales; no es cripto spot; costes y diversificación son parte del resultado |
| Hurst, Ooi, Pedersen (2017), *J. Portfolio Management* | Tendencia en 67 mercados desde 1880; resultados brutos y netos de costes simulados; caídas importantes | Futuros, no spot; datos históricos reconstruidos |
| Liu, Tsyvinski, Wu (2022), *J. Finance* 77(2), 1133-1177 (NBER w25882 en 2019) | Tres factores (mercado, tamaño, momentum) explican el corte transversal de retornos cripto | Corte transversal de muchas monedas, incluidas muchas ilíquidas; no dice nada de un sistema de reglas en BTC/ETH por sí solo |
| Gerritsen, Bouri, Ramezanifar, Roubaud (2020), *Finance Research Letters* 34, 101263 | Siete indicadores seguidores de tendencia en bitcoin (julio 2010 a enero 2019); mejor la ruptura de rango; RSI y Bollinger peor que comprar y mantener | Periodo dominado por una subida enorme desde casi cero; texto completo restringido |
| Hudson y Urquhart (2021), *Annals of Operations Research* 297, 191-220 | Cerca de 15.000 reglas en BTC, LTC, ETH, XRP; encuentran poder predictivo tras corregir por data snooping | Pocas monedas y periodo corto; no pude comprobar cómo se trataron los costes |
| Estudios de Ichimoku (Deng et al. 2021, *Int. J. Finance & Economics* 26(4), 5321-5336; otros) | Acciones y divisas, resultados que dependen del mercado y del periodo; en un subperiodo posterior no generaron valor de forma consistente | No hay en los resultados un estudio sobre cripto; la tesis universitaria citada tiene poco peso |

**Lectura honesta:** que haya papers con resultados positivos en cripto no responde si una regla concreta batirá a comprar y mantener a partir de hoy, y la cripto tuvo subidas extraordinarias en casi todas las muestras. No se debe usar esta tabla como prueba, sino como lista de lectura.

## 3. Ventanas cortas (intradía)

- **Coste por operación frente a edge por operación.** Edge por operación es la ganancia media esperada de una operación antes de costes. Para que merezca la pena, edge > comisión de entrada + comisión de salida + deslizamiento + medio spread de entrada y de salida (+ impacto si el tamaño es grande). Con la comisión de partida del backtest (0,1 % por lado) el coste mínimo ida y vuelta es 0,2 %. Ejemplo ilustrativo (no es un dato): una estrategia horaria que opera una vez al día paga ≈0,2 % × 365 ≈ 73 % de capital al año solo en comisiones.
- **Por qué dominan los costes.** El tamaño de los movimientos esperables en una vela corta es pequeño frente a un coste fijo por operación, y el número de operaciones crece al acortar el plazo. Los costes escalan con la frecuencia; el edge, en general, no. (Razonamiento aritmético; Convención.)
- **Maker frente a taker.** Una orden de mercado (taker) quita liquidez y paga la comisión taker y cruza el spread. Una orden límite (maker) aporta liquidez y suele pagar menos, pero **puede no ejecutarse** (se pierde la operación o se ejecuta solo cuando el precio ya va en contra, «selección adversa»). Lo que Binance publica sobre sus tarifas concretas está en la sección 5 (No verificado).
- **Requisitos de ejecución y datos.** Estrategias de segundos o minutos necesitan: libro de órdenes (`depth`) y trades, no solo velas; latencia y gestión de órdenes parciales y cancelaciones; límites de peticiones. Lo verificado en la doc oficial: `klines` admite intervalos desde `1s`; `depth` pesa de 5 a 500 según el límite pedido; el límite de peso por IP en `exchangeInfo` es 6000 por minuto en la respuesta real observada (sección 5). El backtester actual ejecuta a la apertura de la vela siguiente, sin libro ni spread: **no modela** nada de esto (ver `docs/backtesting.md`).
- **Evidencia de rentabilidad intradía.** No encontré ni leí ningún estudio que la respalde. En la búsqueda aparecieron trabajos sobre microestructura cripto (Makarov y Schoar 2020 sobre arbitraje entre mercados; Easley, O'Hara y colegas 2024 sobre microestructura) y un artículo sobre la eliminación de comisiones en Binance (la ficha dice «Galati 2024, JBF», autor no confirmado). Contenido No verificado.

## 4. Validación

Existencia de las herramientas confirmada en registros bibliográficos; su contenido es No verificado.

- **Sobreajuste del backtest y data snooping.** Si se prueban N reglas sobre los mismos datos, la mejor tiene un buen resultado por azar aunque ninguna valga. Park e Irwin (2007) lo citan como fallo metodológico de gran parte de la literatura de reglas técnicas (resumen de buscador).
- **Sesgo de selección y de supervivencia.** Elegir entre varias variantes y publicar la mejor (`docs/backtesting.md` reconoce que Ichimoku diario se eligió «entre varias estrategias, variantes y timeframes» sobre BTC 2020-2026). Supervivencia: BTC y ETH son los activos que sobrevivieron y se revalorizaron; elegirlos hoy es mirar atrás con el resultado conocido.
- **Pruebas múltiples.** Harvey, Liu y Zhu (2016, *Review of Financial Studies* 29(1), 5-68) proponen, según su resumen, exigir un t-ratio superior a 3,0 para un factor nuevo. Harvey y Liu (2015, «Backtesting», *J. Portfolio Management*) mencionan el descuento del 50 % a los Sharpe de backtests como regla práctica.
- **Métricas ajustadas.** Bailey, Borwein, López de Prado y Zhu (2017, *Journal of Computational Finance* 20(4): Probabilidad de Sobreajuste del Backtest, PBO, con validación cruzada combinatoria simétrica); Bailey y López de Prado (2014, «The Deflated Sharpe Ratio», SSRN 2460551: corrige por selección, no normalidad y número de pruebas). White (2000, *Econometrica* 68(5), «A Reality Check for Data Snooping») y Hansen (2005, *J. Business & Economic Statistics*, «A Test for Superior Predictive Ability») son contrastes con bootstrap contra un benchmark.
- **Muestra / fuera de muestra y walk-forward.** Convención. Walk-forward: reajustar con una ventana móvil y evaluar siempre en el tramo siguiente. El repo ya tiene `--split` (70/30) y `--by-year`.
- **Lo que se deduce para el proyecto:** ver sección 7.

## 5. Datos oficiales de Binance

Consultado el 2026-12-11. «Oficial leído» = leído en `raw.githubusercontent.com/binance/binance-spot-api-docs`.

| Dato | Resultado | Estado |
| --- | --- | --- |
| `data-api.binance.vision` | La doc dice: «These URLs do not require any authentication… and serve only public market data». Lista de endpoints REST: `aggTrades`, `avgPrice`, `depth`, `exchangeInfo`, `klines`, `ping`, `ticker`, `ticker/24hr`, `ticker/bookTicker`, `ticker/price`, `time`, `trades`, `uiKlines`. WebSocket: `data-stream.binance.vision` (`wss://data-stream.binance.vision:443/ws/btcusdt@kline_1m`), sin user data streams | Sólida (oficial leído) |
| Límites de `data-api.binance.vision` | Medición real hoy: `GET /api/v3/exchangeInfo` devuelve `REQUEST_WEIGHT` 6000/minuto, `ORDERS` 100 por 10 s y 200000 por día, `RAW_REQUESTS` 300000 por 5 min; las respuestas traen `x-mbx-used-weight-1m`. La doc dice que 429 exige frenar, que repetir tras 429 provoca baneo de IP (418) de 2 minutos a 3 días y que los límites son por IP | Sólida para la doc; la tabla de límites es una medición puntual del 2026-12-11 (el ejemplo de `exchangeInfo` en la doc tiene otros números, así que la doc no fija esos valores) |
| `klines` | Peso 2, `limit` por defecto 500, máximo 1000, intervalos `1s`…`1M`, `timeZone` opcional, datos de la base de datos | Sólida |
| Testnet spot | Misma API cambiando URLs (`https://testnet.binance.vision/api`); solo endpoints `/api` (no `/sapi`); saldos virtuales que no se pueden mover fuera; se reinicia aproximadamente una vez al mes «sin notificación previa» (última reset documentada 2026-12-02); las claves API se conservan; límites y filtros «generalmente los mismos» que en producción | Sólida (oficial leído, `testnet/general-info.md` y `testnet/CHANGELOG.md`) |
| Cómo saber tus comisiones reales | `GET /api/v3/account/commission` (requiere clave) o una orden de prueba con `computeCommissionRates`; la FAQ avisa de que sus cifras de ejemplo son ficticias | Sólida (oficial leído) |
| Tarifas spot (maker/taker, estándar y BNB) | **No se pudo abrir la página oficial.** Resultados de búsqueda de terceros y publicaciones de Binance Square indican 0,100 % maker y 0,100 % taker para usuario estándar y hasta 25 % de descuento pagando en BNB (0,075 %). La FAQ de comisiones oficial leída muestra un `discount` de ejemplo de 0,25 con activo BNB, pero sus cifras son ficticias | No verificado |
| Mecánica de funding de perpetuos | Sin acceso a la FAQ oficial. Según el buscador: pago cada 8 h (00:00, 08:00, 16:00 UTC) por defecto, componente de interés fijo 0,03 % diario (0,01 % por intervalo), topes por contrato (mencionan ±3 % para contratos con apalancamiento máximo ≤25x y ±0,3 % para BTCUSDT en un aviso de 2025) y paso a intervalos de 4 h o 1 h si se toca el tope. La referencia para valores actuales sería `GET /fapi/v1/fundingInfo` (bloqueada) | No verificado |
| Contratos sobre plata (XAG) | Según el buscador, Binance lanzó en enero de 2026 perpetuos «TradFi» XAUUSDT y XAGUSDT, liquidados en USDT, 24/7, hasta 50x, en futuros USDⓈ-M, sin propiedad del subyacente; la plata no está en el spot (coherente con `docs/backtesting.md`). Noticias de terceros, no el anuncio oficial | No verificado |

## 6. Estado en el repo por familia

Fuente: `docs/backtesting.md` y `docs/architecture.md`. Solo se copian cifras que aparecen allí.

| Familia | Hipótesis | Funciona en (hipótesis) | Falla en (hipótesis) | Evidencia (ver sección 2) | Estado en el repo |
| --- | --- | --- | --- | --- | --- |
| Cruce de medias | Persistencia | Tendencia | Lateral | Reglas clásicas: mixta, No verificado | Implementada (`sma-cross`); sin resultado documentado en `docs/backtesting.md` |
| Donchian | Ruptura | Tendencia | Lateral | Ruptura de rango destacada en Gerritsen et al. (resumen), No verificado | No implementada |
| Ichimoku | Tendencia compuesta | Tendencia | Lateral | Escasa y mixta fuera de cripto, No verificado | Implementada. Diario BTC/ETH: BTC 2017-09→2020-02 +33,6 % frente a +10,8 % de comprar y mantener (caída máx. 66,7 % frente a 83,2 %); BTC 2020-03→2026-11 +848,9 % frente a +514,5 %; ETH 2017-09→2020-02 +106,4 % frente a −34,6 %, **no confirmada**; ETH 2020-03→2026-11 +942,8 % frente a +702,9 %. Criterio y limitaciones en `docs/backtesting.md` |
| RSI / Bollinger | Reversión | Rango | Tendencia | Peor que comprar y mantener en un estudio de bitcoin (resumen), No verificado | No implementadas |
| Momentum (series y transversal) | Persistencia | Tendencia / universo amplio | Giros | Futuros: amplia en los papers citados, No verificado | No implementado; el transversal exige más activos de los que hay |
| Ruptura de volatilidad | Expansión tras compresión | Arranque de tendencia | Lateral | No encontrada | No implementada |
| Filtro ADX | Operar solo con tendencia | Tendencia | Retraso | No encontrada | Implementado (`--adx-min`, `--adx-period`), sin resultado documentado |
| Stop ATR | Salida según volatilidad | Cualquiera | Huecos | No encontrada | Implementado (`--trailing-atr`, `--atr-period`), sin resultado documentado |
| Dimensionado | Riesgo constante / Kelly | Con volatilidad estable | Volatilidad que salta | Moreira y Muir (2017) existe, No verificado | Solo `--position-size` fijo; no hay volatility targeting ni Kelly |
| Cortos | Beneficiarse de caídas | Mercados bajistas | Subidas | No encontrada | Implementados a 1x (`--short`, `--funding-rate`); `docs/backtesting.md` los califica de «cota optimista» |

## 7. Implicaciones para megamind

Prioridad 1 (barato, protege todo lo demás):

1. **Contar las pruebas.** Anotar cuántas estrategias, variantes y timeframes se han probado sobre cada tramo. Sin ese número no se puede ajustar nada por pruebas múltiples. Hoy `docs/backtesting.md` reconoce la selección pero no la cifra.
2. **Reservar un tramo que no se toque.** Los tramos de 2017-2020 son lo único no visto al elegir Ichimoku (según `docs/backtesting.md`); no usarlos para ajustar más. Lo que venga después debería evaluarse en datos que aún no existen (paper trading en el testnet de spot).
3. **Medir con costes realistas.** Leer la comisión real de la cuenta con `GET /api/v3/account/commission` en el testnet y barrer `--fee` (0,1 %, 0,075 % y más alto) para ver cuánto aguanta cada resultado.

Prioridad 2 (diseñar):

4. **Una familia de tendencia más sencilla como control**, por ejemplo canales de Donchian: pocas decisiones, parámetros fijados a priori. Sirve para ver si la ventaja de Ichimoku viene de Ichimoku o de «seguir la tendencia».
5. **Dimensionado por volatilidad** (volatility targeting) frente al tamaño fijo, como mejora de riesgo y no de rentabilidad; medir con caída máxima.
6. **Reportar más que rentabilidad:** número de operaciones, rentabilidad media por operación frente a coste por operación, Sharpe y su incertidumbre.

Prioridad 3 (después):

7. Implementar las métricas ajustadas (Deflated Sharpe, PBO) cuando haya 3+ estrategias comparables (coherente con «Optimización de parámetros» en `docs/architecture.md`), tras leer los papers.
8. Perpetuos con funding variable y XAG: solo cuando se verifique la documentación oficial; el modelo actual usa una tasa constante.

Qué no hacer por ahora:

- **No ir a ventanas cortas** (minutos o segundos): el backtester no tiene libro de órdenes ni spread, y no hay evidencia leída que lo respalde.
- **No optimizar parámetros** sobre BTC 2020-2026 mientras no se cuente el número de pruebas.
- **No momentum transversal** con solo BTC y ETH.

## 8. No verificado / pendiente

- **Todos los papers de la sección 2 y 4:** solo se vio su registro bibliográfico y un resumen del buscador. Hay que leerlos antes de citarlos en una decisión. Prioridad de lectura: Park-Irwin 2007, Hudson-Urquhart 2021, Gerritsen et al. 2020, Bailey-López de Prado 2014, Harvey-Liu-Zhu 2016.
- **Definiciones, autores y parámetros de la sección 1** (Wilder, Donchian, Hosoda, Bollinger, LeBeau, Kelly): de memoria, sin fuente abierta. Los años (Wilder 1978, Kelly 1956) tampoco se contrastaron.
- **Binance:** tarifas spot, funding, topes, intervalos de funding y contratos de plata. Para verificarlo hay que permitir `www.binance.com` y `developers.binance.com`.
- **Evidencia de rentabilidad en intradía:** no encontrada ni leída.
- **Estudios de Ichimoku en cripto:** no encontrados.
- **Modelos de costes para BTC/ETH en spot:** spread y deslizamiento reales no medidos.

## 9. Fuentes

Leídas: «entera» solo se usa si abarqué el fichero completo con las partes relevantes; «en parte» si leí solo secciones.

### Leídas (oficiales y propias)

1. Binance, *Market Data Only URLs* (`faqs/market_data_only.md`), binance-spot-api-docs. https://raw.githubusercontent.com/binance/binance-spot-api-docs/master/faqs/market_data_only.md. Leída entera.
2. Binance, *Spot API REST* (`rest-api.md`), binance-spot-api-docs. https://raw.githubusercontent.com/binance/binance-spot-api-docs/master/rest-api.md. Leída en parte (límites de IP, `exchangeInfo`, `klines`, `depth`, comisión de órdenes de prueba).
3. Binance, *Commission Rates* (`faqs/commission_faq.md`). https://raw.githubusercontent.com/binance/binance-spot-api-docs/master/faqs/commission_faq.md. Leída en parte (primeras secciones).
4. Binance, *Testnet General Info* (`testnet/general-info.md`). https://raw.githubusercontent.com/binance/binance-spot-api-docs/master/testnet/general-info.md. Leída en parte (URLs, restricciones, reinicios).
5. Binance, *CHANGELOG for Binance SPOT Testnet*. https://raw.githubusercontent.com/binance/binance-spot-api-docs/master/testnet/CHANGELOG.md. Leída en parte (primeras entradas, hasta 2026-12-11).
6. Binance, `data-api.binance.vision`, respuestas reales a `GET /api/v3/exchangeInfo?symbol=BTCUSDT` y `GET /api/v3/klines`, medidas el 2026-12-11 (no es documentación).
7. Binance, *binance-public-data* README (menciona `data.binance.vision`). https://raw.githubusercontent.com/binance/binance-public-data/master/README.md. Leída en parte (solo para saber qué hay; `data.binance.vision` está bloqueado).
8. Repo megamind: `docs/backtesting.md`, `docs/architecture.md`, `docs/good-practices.md`. Leídas enteras.

### Solo vistas en resultados de búsqueda (resumen o metadatos; NO abiertas)

9. Brock, Lakonishok, LeBaron (1992). «Simple Technical Trading Rules and the Stochastic Properties of Stock Returns». *Journal of Finance* 47(5), 1731-1764. https://ideas.repec.org/a/bla/jfinan/v47y1992i5p1731-64.html
10. Park, Irwin (2007). «What Do We Know About the Profitability of Technical Analysis?». *Journal of Economic Surveys* 21(4), 786-826. https://ideas.repec.org/a/bla/jecsur/v21y2007i4p786-826.html
11. Moskowitz, Ooi, Pedersen (2012). «Time Series Momentum». *Journal of Financial Economics* 104(2), 228-250. https://econpapers.repec.org/RePEc:eee:jfinec:v:104:y:2012:i:2:p:228-250
12. Hurst, Ooi, Pedersen (2017). «A Century of Evidence on Trend-Following Investing». *Journal of Portfolio Management*. https://www.aqr.com/library/journal-articles/a-century-of-evidence-on-trend-following-investing
13. Liu, Tsyvinski, Wu (2022). «Common Risk Factors in Cryptocurrency». *Journal of Finance* 77(2), 1133-1177. https://econpapers.repec.org/RePEc:bla:jfinan:v:77:y:2022:i:2:p:1133-1177 (versión NBER w25882: https://www.nber.org/papers/w25882)
14. Gerritsen, Bouri, Ramezanifar, Roubaud (2020). «The profitability of technical trading rules in the Bitcoin market». *Finance Research Letters* 34, 101263. https://ideas.repec.org/a/eee/finlet/v34y2020ics1544612319303770.html
15. Hudson, Urquhart (2021). «Technical trading and cryptocurrencies». *Annals of Operations Research* 297, 191-220. https://link.springer.com/article/10.1007/s10479-019-03357-1
16. Deng et al. (2021). «The profitability of Ichimoku Kinkohyo based trading rules in stock markets and FX markets». *International Journal of Finance & Economics* 26(4), 5321-5336. https://ideas.repec.org/a/wly/ijfiec/v26y2021i4p5321-5336.html (autores completos no confirmados)
17. Bailey, Borwein, López de Prado, Zhu (2017). «The Probability of Backtest Overfitting». *Journal of Computational Finance* 20(4). https://papers.ssrn.com/abstract=2326253
18. Bailey, López de Prado (2014). «The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality». https://papers.ssrn.com/abstract=2460551
19. Harvey, Liu, Zhu (2016). «... and the Cross-Section of Expected Returns». *Review of Financial Studies* 29(1), 5-68. https://www.nber.org/papers/w20592
20. Harvey, Liu (2015). «Backtesting». *Journal of Portfolio Management*. https://people.duke.edu/~charvey/Research/Published_Papers/P120_Backtesting.PDF
21. White (2000). «A Reality Check for Data Snooping». *Econometrica* 68(5). https://econometricsociety.org/publications/econometrica/browse/2000/09/01/reality-check-data-snooping
22. Hansen (2005). «A Test for Superior Predictive Ability». *Journal of Business & Economic Statistics*. Sin URL primaria confirmada (solo apareció en un repositorio de terceros).
23. Jegadeesh, Titman (1993). «Returns to Buying Winners and Selling Losers: Implications for Stock Market Efficiency». *Journal of Finance* 48(1). Sin URL primaria abierta.
24. Moreira, Muir (2017). «Volatility-Managed Portfolios». *Journal of Finance* 72(4), 1611-1644. https://www.nber.org/papers/w22208
25. Makarov, Schoar (2020). «Trading and Arbitrage in Cryptocurrency Markets». *Journal of Financial Economics* 135(2), 293-319. https://dspace.mit.edu/handle/1721.1/130495
26. Easley, O'Hara, Yang, Zhang (2024). «Microstructure and Market Dynamics in Crypto Markets». SSRN 4814346. Solo resumen.
27. Binance, funding rates FAQ (https://www.binance.com/en/support/faq/360033525031), tarifas (`binance.com/en/fee/trading`) y anuncio de TradFi Perps (visto como noticia de The Block, https://www.theblock.co/post/384743/binance-gold-silver-perpetual-contracts-usdt-settled). **No abiertas.**

### Hosts bloqueados por el proxy

`arxiv.org`, `www.nber.org`, `papers.ssrn.com`, `www.binance.com`, `developers.binance.com`, `binance-docs.github.io`, `data.binance.vision`, `testnet.binance.vision`, `fapi.binance.com`, `api.binance.vision`, `doi.org`, `api.crossref.org`, `ideas.repec.org`, `econpapers.repec.org`, `www.econbiz.de`, `en.wikipedia.org`, `docs.python.org`, `www.jstor.org`, `onlinelibrary.wiley.com`, `academic.oup.com`, `www.sciencedirect.com`, `www.aqr.com`, `core.ac.uk`, `www.researchgate.net`, `scholar.google.com`. `api.binance.com` responde 451 (no disponible por región). Permitidos: `raw.githubusercontent.com`, `data-api.binance.vision`, `pypi.org`, `api.github.com` (sin acceso a repos).
