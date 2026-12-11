# Investigación: fundamentos para diseñar estrategias

Consultado el **2026-12-11**. Objetivo: entender qué hace cada familia de estrategias, para qué sirve y qué dice la evidencia, para decidir qué diseñar en megamind.

## Aviso de alcance (leer primero)

Esta es la **segunda versión**. La primera se escribió con el proxy bloqueando casi todo y se apoyaba en resúmenes del buscador; esta versión ya pudo abrir `arxiv.org`, `www.nber.org` e `ideas.repec.org`. Qué se leyó realmente, por fuente, está en la sección 9 (columna «Lectura»): **entera**, **en parte** o **solo abstract**.

Limitaciones que siguen vigentes:

- **De la mayoría de los papers clásicos solo se pudo leer el abstract** (en RePEc), no el texto: sus editoriales y SSRN/AQR no están disponibles (`papers.ssrn.com` devuelve 403 de SSRN). Un abstract basta para saber qué afirman los autores, no para juzgar cómo lo calcularon. Se marca en cada caso.
- **Binance.** `www.binance.com` y `developers.binance.com` responden con un reto de JavaScript del WAF (HTTP 202, cabecera `x-amzn-waf-action: challenge`, cuerpo vacío): no se pueden leer sin un navegador y **no se intentó sortearlo**. Tarifas spot, funding y contratos XAG siguen sin verificarse en la fuente oficial. Sí se leyó la documentación oficial de la API spot publicada en GitHub (`raw.githubusercontent.com/binance/binance-spot-api-docs`) y se midió `data-api.binance.vision`.

Niveles: **Sólida** (afirmación que coincide en varias fuentes leídas, o dato oficial primario leído), **Convención** (definición o práctica habitual, sin prueba empírica de que funcione) y **No verificado** (no pude contrastarlo con una fuente leída). Los resultados de **un solo estudio** no pasan de «un estudio dice»: se describen, no se elevan a Sólida.

## Cambios respecto a la versión anterior

Estas afirmaciones de la primera versión (hechas desde resúmenes del buscador) resultaron **incorrectas o no respaldadas** al leer la fuente:

1. **Hudson y Urquhart (2021).** Dije «BTC, LTC, ETH y XRP». El abstract dice dos mercados de Bitcoin y tres criptomonedas más (sin nombrarlas). Dije que no pude comprobar los costes: sí los tratan (costes de equilibrio, «breakeven», superiores a los habituales en cripto). Y omití lo más importante para nosotros: **no hay predictibilidad para Bitcoin en el periodo fuera de muestra** (sí en otras criptomonedas).
2. **Gerritsen et al. (2020).** Dije que RSI y Bollinger rendían peor que comprar y mantener. **El abstract no lo dice**: eso venía del resumen del buscador y lo he retirado. Lo que sí dice: siete indicadores de tendencia, mejora de comprar y mantener medida por Sharpe con bootstrap, sobre todo con la ruptura de rango, y la ventaja aparece en mercados con fuerte tendencia.
3. **Brock et al. (1992).** Atribuí a Park-Irwin que trabajos posteriores achacan parte del resultado al data snooping. Park-Irwin lo dicen de «la mayoría de los estudios» en general, no de este. Además, Bajgrowicz y Scaillet (2012, leído) muestran sobre el mismo Dow Jones (1897-2011) que, con costes bajos, la rentabilidad en muestra desaparece.
4. **Jegadeesh y Titman (1993).** Cité una muestra «1965-1989» que el abstract no contiene; retirado. El abstract confirma retornos positivos a 3-12 meses y que parte del efecto se disipa en los dos años siguientes.
5. **Moreira y Muir (2017).** Afirmé que «un replicador reportó resultados mixtos»: no lo pude verificar y lo retiro. Lo que sí leí del paper: abstract (equity factors y carry de divisas, no cripto) y su sección de costes de transacción.
6. **Harvey y Liu (2015).** El «descuento del 50 %» venía del buscador; no abrí el artículo y lo muevo a «No verificado».
7. **Hurst, Ooi, Pedersen (2017).** Los detalles de 67 mercados y 1880 eran del buscador; **sigue sin abrirse** ni su abstract. Pasa a No verificado, con solo descripciones de terceros (arXiv 2607.01550).
8. **Bailey y López de Prado (2014)** se publicó en *Journal of Portfolio Management* 40(5), 94-107 (según artículos que lo citan); antes lo daba como SSRN.

## Resumen ejecutivo

1. **No hay evidencia leída de que una regla técnica bata a comprar y mantener en BTC/ETH después de costes y fuera de muestra.** Lo contrario tampoco está demostrado: la evidencia es mixta y cambia con el periodo. (Sólida como estado de la literatura leída; el abstract de Park-Irwin 2007 cuenta 56 estudios modernos positivos, 20 negativos y 19 mixtos de 95, y señala data snooping y costes mal estimados.)
2. **Costes:** Bajgrowicz y Scaillet (2012, abstract leído) encuentran en el Dow Jones 1897-2011 que, incluso en muestra, la rentabilidad de las reglas técnicas desaparece con costes bajos y que no se podían elegir ex ante las mejores. Es acciones, no cripto. Un solo estudio.
3. **Cripto, tendencia:** Hudson-Urquhart (2021, abstract leído) hallan predictibilidad y rentabilidad con ~15.000 reglas y costes de equilibrio por encima de los habituales, pero **sin predictibilidad para Bitcoin fuera de muestra**. Rozario et al. (2020, arXiv, leído casi entero) obtienen 255 % anualizado con medias móviles sobre BTC 2011-2019 **suponiendo costes nulos**, sin Sharpes predecibles en las ventanas de entrenamiento de un año de 2015-2018 y sin estrategias de tendencia intradía rentables en BTCUSD spot. Preprint. Un estudio cada uno: No verificado como conclusión general.
4. **Momentum transversal en cripto:** Liu-Tsyvinski-Wu (NBER 2019, leído en parte) muestran momentum semanal de 1-4 semanas con ~2,5-4,1 % semanal long-short sobre 1.707 monedas (2014-2018), solo significativo en monedas por encima de la mediana de tamaño y **sin costes ni viabilidad de cortos en el cálculo base** (lo dicen ellos). No aplica a un universo de BTC y ETH.
5. **Ichimoku:** Deng et al. (2021, abstract leído): con 9/26/52 hay estrategias rentables en un subperiodo de acciones y divisas, pero en el segundo subperiodo fallan; tras barrido de parámetros solo algunas serían rentables en índices y ninguna en divisas. No hay estudio sobre cripto. Lo nuestro: Ichimoku diario limitó la caída máxima frente a comprar y mantener en 4 de 4 tramos BTC/ETH (`docs/backtesting.md`), pero queda **no confirmada** en ETH 2017-2020 y se eligió entre varias variantes.
6. **Ventanas cortas:** no hay evidencia leída a favor. Rozario et al. señalan la ausencia de tendencia intradía rentable en BTCUSD spot; Kurth et al. (arXiv, julio de 2026, abstract e introducción leídos) documentan que en ~100 futuros las tendencias de corto plazo dejaron de dar retornos fiables desde ~2009. Son preprints y no son spot cripto.
7. **Validación (Sólida en el marco, No verificado en el detalle):** Harvey-Liu-Zhu (NBER 2014, leído en parte) exigen t > 3,0 para un factor nuevo por pruebas múltiples. PBO, Deflated Sharpe, Reality Check y SPA existen (registros leídos), pero no pude leer ninguno de los cuatro.
8. **Binance, doc oficial leída (Sólida):** `data-api.binance.vision` sirve solo datos de mercado públicos sin clave; `klines` máximo 1000 velas, peso 2; testnet spot con saldos virtuales y reinicios aproximadamente mensuales sin aviso. Medido hoy: `exchangeInfo` en `data-api.binance.vision` da 6000 de peso por minuto.
9. **Binance, No verificado:** tarifas spot (0,1 %/0,1 % y 25 % de descuento con BNB), funding de perpetuos y contratos XAG/XAU solo se vieron en resultados de búsqueda de terceros; las páginas oficiales están detrás de un reto JavaScript.
10. **Recomendación principal:** antes de más estrategias, **contar las variantes probadas**, reservar un tramo que no se toque, medir con costes realistas y exigir que lo que se elija sobreviva fuera de muestra (el caso de Bitcoin en Hudson-Urquhart es el aviso). Ver sección 7.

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
| Volatility targeting | Mantener riesgo constante escalando la posición | Volatilidad objetivo y ventana de estimación | Reduce exposición en turbulencia | Volatilidad que sube de golpe | Moreira y Muir (2017, abstract y sección de costes leídos): alfa en factores de renta variable y carry, no en cripto; Kim, Tse y Wald (2016, abstract) atribuyen los resultados de Moskowitz et al. sobre todo al escalado por volatilidad |
| Criterio de Kelly | Fracción óptima a apostar con edge conocido (J. L. Kelly, 1956) | Se usa Kelly fraccionado en la práctica | Con edge y varianza bien estimados | Edge sobreestimado: el exceso de apuesta destruye capital | Muy sensible al error de estimación |
| Posiciones cortas | Beneficiarse de caídas | 1x en nuestro backtest | Mercados bajistas | Subidas bruscas, coste de préstamo/funding | Pérdida teóricamente ilimitada; en nuestro simulador acotada a 1x |

## 2. Evidencia empírica

Columna «Lectura»: **abstract** = solo el resumen (en RePEc/NBER); **parte** = leí secciones del texto; **casi entera** = leí el texto principal. Nada de lo que sigue es «Sólida» por sí solo: cada fila es lo que **un estudio** afirma.

| Estudio | Qué afirma (según lo leído) | Limitaciones | Lectura |
| --- | --- | --- | --- |
| Brock, Lakonishok, LeBaron (1992), *J. Finance* 47(5), 1731-1764 | Cruces de medias y ruptura de rango sobre el Dow Jones 1897-1986, con bootstrap: «fuerte apoyo» a las reglas; los retornos no son coherentes con cuatro modelos nulos (paseo aleatorio, AR(1), GARCH-M, EGARCH); tras señales de compra, mayor retorno y menos volatilidad que tras ventas | Un solo índice; el abstract no dice nada de costes | abstract |
| Bajgrowicz, Scaillet (2012), *J. Financial Economics* 106(3), 473-491 | Revisa las reglas técnicas sobre el Dow Jones 1897-2011 con control de falsos descubrimientos (FDR): ex ante no se habrían podido elegir las mejores reglas y, incluso en muestra, **costes bajos anulan la rentabilidad**; «cuestionan seriamente» el valor económico documentado para periodos antiguos | Acciones (un índice), no cripto | abstract |
| Park, Irwin (2007), *J. Economic Surveys* 21(4), 786-826 | Revisión: de 95 estudios «modernos», 56 positivos, 20 negativos y 19 mixtos; beneficios en varios mercados «al menos hasta principios de los 90»; casi todos con defectos (data snooping, selección ex post de reglas, riesgo y costes mal estimados) | Es un recuento de estudios, no un meta-análisis con ajuste | abstract |
| Moskowitz, Ooi, Pedersen (2012), *J. Financial Economics* 104(2), 228-250 | Momentum de series temporales en cada uno de 58 futuros líquidos (índices, divisas, materias primas, bonos); persistencia de 1 a 12 meses que se revierte en parte; cartera diversificada con alfa y poca exposición a factores; los especuladores ganan a costa de los coberturistas | Futuros, no spot cripto | abstract |
| Kim, Tse, Wald (2016), *J. Financial Markets* 30, 103-124 | Sostienen que los resultados de Moskowitz et al. se deben sobre todo al **escalado por volatilidad**, no al momentum: sin escalar, momentum y comprar y mantener rinden parecido y sus alfas no difieren significativamente | Un estudio de réplica; se apoya en futuros | abstract |
| Hurst, Ooi, Pedersen (2017), *J. Portfolio Management* 44(1), 15-29 | **No leído.** Solo descripciones de terceros («137 años», mezcla de señales de 1, 3 y 12 meses) | Todo | ninguna |
| Kurth, Eisler, Rej, Bouchaud (2026), arXiv 2607.01550 (preprint) | Tendencia rentable en promedio durante dos siglos (citando a Hurst et al., Lempérière et al.), pero **desde ~2009 las tendencias de corto plazo no dan retornos fiables** en ~100 futuros 1995-2025; lo atribuyen a un mecanismo de microestructura (tamaño de tick normalizado por volatilidad) | Futuros, preprint no revisado por pares, es su interpretación | abstract + introducción |
| Gerritsen, Bouri, Ramezanifar, Roubaud (2020), *Finance Research Letters* 34 | Siete indicadores de tendencia en Bitcoin (jul 2010-ene 2019); la ruptura de rango bate a comprar y mantener por Sharpe con bootstrap; la ventaja se da sobre todo en mercados con fuerte tendencia | Periodo de enorme subida inicial; abstract sin costes | abstract |
| Hudson, Urquhart (2021), *Annals of Operations Research* 297(1), 191-220 | ~15.000 reglas de 5 clases en dos mercados de Bitcoin y otras tres criptomonedas: predictibilidad y rentabilidad significativas, **costes de equilibrio superiores a los habituales en cripto**, confirmado con procedimientos de pruebas múltiples; mejor rentabilidad ajustada al riesgo que comprar y mantener (protege de caídas largas); **sin predictibilidad para Bitcoin fuera de muestra** (sí en otras) | Solo abstract; no sé cómo se midieron los costes | abstract |
| Rozario, Holt, West, Ng (2020), arXiv 2009.12155 (preprint) | Medias móviles SMA/EMA/DEMA sobre BTCUSD de Bitstamp, hora a hora, 13-sep-2011 a 12-dic-2019, parámetros reoptimizados cada año (walk-forward): 255 % anualizado combinado; ventanas largas ~10 y ~40 días rinden de forma consistente con Sharpe entre 0,5 y 1,5, con caída en los últimos años; **asumen costes, spread, deslizamiento e impacto nulos**; con un año de entrenamiento 2015-2018 no hay Sharpes predecibles y atractivos; **«ausencia notable de estrategias de tendencia intradía rentables en BTCUSD spot»** | Preprint; autores afiliados a Globe Research; muestra dominada por la subida de Bitcoin; sin costes | casi entera |
| Liu, Tsyvinski, Wu (NBER w25882, mayo 2019; *J. Finance* 77(2), 2022) | 1.707 monedas 2014-2018; tres factores (mercado, tamaño, momentum) explican el corte transversal; momentum de 1-4 semanas da 2,5-4,1 % semanal long-short; el momentum es significativo solo en monedas por encima de la mediana de tamaño (4,2 % semanal) y no en las pequeñas (0,6 %, no significativo); **los autores advierten de que no cuentan costes ni la viabilidad de vender en corto** (probaron a cortar Bitcoin en su lugar) | Versión de trabajo, no la publicada; corte transversal de semanas, no una regla sobre BTC solo | parte |
| Deng, Yu, Wei, Yang, Shimada (2021), *Int. J. Finance & Economics* 26(4), 5321-5336 | Ichimoku con 9/26/52 sobre cuatro índices bursátiles (1995-2018) y cuatro pares de divisas (2003-2018): varias estrategias rentables en el subperiodo 1, pero en el subperiodo 2 «no crearon valor de forma consistente»; el barrido de parámetros sugiere que algunas podrían ser rentables en índices y **ninguna en divisas** | Sin cripto; solo abstract | abstract |
| Jegadeesh, Titman (1993), *J. Finance* 48(1), 65-91 | Comprar ganadores y vender perdedores da retornos positivos significativos a 3-12 meses; no se explican por riesgo sistemático; parte se disipa en los dos años siguientes | Acciones | abstract |
| Moreira, Muir (2017), *J. Finance* 72(4); NBER w22208 | Carteras que toman menos riesgo cuando la volatilidad es alta dan alfas grandes y mejor Sharpe en factores de renta variable y carry de divisas; mencionan que sus resultados sobreviven a costes de transacción realistas (sección 3.2) | Acciones y divisas, no cripto | abstract + sección de costes |

**Lectura honesta.** Los tres hechos que sobreviven a lo leído son: (a) la literatura de reglas técnicas es mixta y reconoce sus propios sesgos (Park-Irwin; Bajgrowicz-Scaillet); (b) en cripto hay resultados favorables a la tendencia, pero con costes nulos o supuestos y con ausencia de predictibilidad fuera de muestra en Bitcoin (Hudson-Urquhart; Rozario et al.); (c) la evidencia a favor del momentum es sobre todo en futuros diversificados y, en cripto, transversal con monedas grandes. Ningún estudio leído responde si una regla concreta batirá a comprar y mantener en BTC/ETH spot a partir de hoy. Tómese esta tabla como lista de lectura y de cautelas, no como prueba.

## 3. Ventanas cortas (intradía)

- **Coste por operación frente a edge por operación.** Edge por operación es la ganancia media esperada de una operación antes de costes. Para que merezca la pena, edge > comisión de entrada + comisión de salida + deslizamiento + medio spread de entrada y de salida (+ impacto si el tamaño es grande). Con la comisión de partida del backtest (0,1 % por lado) el coste mínimo ida y vuelta es 0,2 %. Ejemplo ilustrativo (no es un dato): una estrategia horaria que opera una vez al día paga ≈0,2 % × 365 ≈ 73 % de capital al año solo en comisiones.
- **Por qué dominan los costes.** El tamaño de los movimientos esperables en una vela corta es pequeño frente a un coste fijo por operación, y el número de operaciones crece al acortar el plazo. Los costes escalan con la frecuencia; el edge, en general, no. (Razonamiento aritmético; Convención.)
- **Maker frente a taker.** Una orden de mercado (taker) quita liquidez y paga la comisión taker y cruza el spread. Una orden límite (maker) aporta liquidez y suele pagar menos, pero **puede no ejecutarse** (se pierde la operación o se ejecuta solo cuando el precio ya va en contra, «selección adversa»). Lo que Binance publica sobre sus tarifas concretas está en la sección 5 (No verificado).
- **Requisitos de ejecución y datos.** Estrategias de segundos o minutos necesitan: libro de órdenes (`depth`) y trades, no solo velas; latencia y gestión de órdenes parciales y cancelaciones; límites de peticiones. Lo verificado en la doc oficial: `klines` admite intervalos desde `1s`; `depth` pesa de 5 a 500 según el límite pedido; el límite de peso por IP en `exchangeInfo` es 6000 por minuto en la respuesta real observada (sección 5). El backtester actual ejecuta a la apertura de la vela siguiente, sin libro ni spread: **no modela** nada de esto (ver `docs/backtesting.md`).
- **Evidencia de rentabilidad intradía.** No encontré ningún estudio que la respalde en cripto spot. Lo leído apunta en contra: Rozario et al. (2020, preprint, texto leído) señalan la «ausencia notable» de estrategias de tendencia intradía rentables en BTCUSD spot (con costes además supuestos nulos en el resto de su análisis), y Kurth et al. (2026, preprint, abstract e introducción) documentan que en futuros las tendencias de corto plazo dejaron de dar retornos fiables desde ~2009. Son dos preprints; no es un resultado establecido. Los trabajos sobre microestructura cripto que aparecieron en búsqueda (Makarov y Schoar 2020; Easley et al. 2024; un artículo sobre la eliminación de comisiones en Binance) **no se abrieron**: No verificado.

## 4. Validación

- **Pruebas múltiples (leído en parte).** Harvey, Liu y Zhu (NBER 20592, 2014; *Review of Financial Studies* 29(1), 2016) proponen un marco de pruebas múltiples y concluyen que un factor nuevo necesita un t-ratio superior a 3,0 en lugar de 2,0; añaden que «la mayoría de los hallazgos publicados en economía financiera son probablemente falsos». Presentan los ajustes de Bonferroni, Holm y Benjamini-Hochberg-Yekutieli. Se refiere a factores del corte transversal, pero la lógica (cuántas veces se ha probado) vale para nosotros. Nivel: Sólida como principio estadístico general (base: este texto leído y el abstract de Park-Irwin sobre data snooping); el umbral concreto 3,0 es de ese estudio.
- **Data snooping en reglas técnicas (abstracts leídos).** Park-Irwin (2007) listan data snooping y selección ex post de reglas como defectos de la mayoría de estudios. Bajgrowicz-Scaillet (2012) muestran que, con el control de falsos descubrimientos, las mejores reglas no se podían identificar ex ante.
- **Fuera de muestra en cripto.** Hudson-Urquhart (2021): la predictibilidad de Bitcoin que aparece en muestra desaparece en el periodo fuera de muestra del estudio (abstract). Rozario et al. (2020) usan reoptimización anual (walk-forward) y no encuentran Sharpes predecibles con un año de entrenamiento en 2015-2018.
- **Sesgo de selección y de supervivencia.** `docs/backtesting.md` reconoce que Ichimoku diario se eligió entre varias variantes sobre BTC 2020-2026. Supervivencia: BTC y ETH son los activos que sobrevivieron; elegirlos hoy ya es mirar atrás con el resultado conocido. Liu-Tsyvinski-Wu declaran que su base incluye monedas activas y desaparecidas «para aliviar el sesgo de supervivencia» (leído).
- **Métricas ajustadas por pruebas múltiples: No verificado el detalle.** Existen: Probability of Backtest Overfitting (Bailey, Borwein, López de Prado, Zhu; *Journal of Computational Finance* 20(4), pp. 39-69, según artículos que la citan); Deflated Sharpe Ratio (Bailey, López de Prado; *Journal of Portfolio Management* 40(5), 94-107, 2014, según artículos que la citan); White (2000), «A Reality Check for Data Snooping», *Econometrica* 68(5), 1097-1126 (registro RePEc leído, sin abstract); Hansen (2005), *J. Business & Economic Statistics* 23(4), 365-380 (visto solo como referencia en resultados de búsqueda). **No pude leer ninguno**; lo que sé del método es de descripciones de terceros: PBO = probabilidad de que la configuración óptima en muestra quede por debajo de la mediana fuera de muestra, estimada con validación cruzada combinatoria simétrica.
- **Muestra / fuera de muestra y walk-forward.** Convención. Walk-forward: reajustar con una ventana y evaluar siempre en el tramo siguiente. El repo ya tiene `--split` (70/30) y `--by-year`.
- Recomendaciones concretas: sección 7.

## 5. Datos oficiales de Binance

Consultado el 2026-12-11. «Oficial leído» = leído en `raw.githubusercontent.com/binance/binance-spot-api-docs` (documentación oficial de Binance alojada en GitHub). Las páginas de `developers.binance.com` y `www.binance.com` (tarifas, derivados) responden con un reto JavaScript del WAF (HTTP 202, cuerpo vacío) y no se pudieron leer.

| Dato | Resultado | Estado |
| --- | --- | --- |
| `data-api.binance.vision` | La doc dice: «These URLs do not require any authentication… and serve only public market data». Lista de endpoints REST: `aggTrades`, `avgPrice`, `depth`, `exchangeInfo`, `klines`, `ping`, `ticker`, `ticker/24hr`, `ticker/bookTicker`, `ticker/price`, `time`, `trades`, `uiKlines`. WebSocket: `data-stream.binance.vision` (`wss://data-stream.binance.vision:443/ws/btcusdt@kline_1m`), sin user data streams | Sólida (oficial leído) |
| Límites de `data-api.binance.vision` | Medición real hoy: `GET /api/v3/exchangeInfo` devuelve `REQUEST_WEIGHT` 6000/minuto, `ORDERS` 100 por 10 s y 200000 por día, `RAW_REQUESTS` 300000 por 5 min; las respuestas traen `x-mbx-used-weight-1m`. La doc dice que 429 exige frenar, que repetir tras 429 provoca baneo de IP (418) de 2 minutos a 3 días y que los límites son por IP | Sólida para la doc; la tabla de límites es una medición puntual del 2026-12-11 (el ejemplo de `exchangeInfo` en la doc tiene otros números, así que la doc no fija esos valores) |
| `klines` | Peso 2, `limit` por defecto 500, máximo 1000, intervalos `1s`…`1M`, `timeZone` opcional, datos de la base de datos | Sólida |
| Testnet spot | Misma API cambiando URLs (`https://testnet.binance.vision/api`); solo endpoints `/api` (no `/sapi`); saldos virtuales que no se pueden mover fuera; se reinicia aproximadamente una vez al mes «sin notificación previa» (última reset documentada 2026-12-02); las claves API se conservan; límites y filtros «generalmente los mismos» que en producción | Sólida (oficial leído, `testnet/general-info.md` y `testnet/CHANGELOG.md`) |
| Cómo saber tus comisiones reales | `GET /api/v3/account/commission` (requiere clave) o una orden de prueba con `computeCommissionRates`; la FAQ avisa de que sus cifras de ejemplo son ficticias | Sólida (oficial leído) |
| Tarifas spot (maker/taker, estándar y BNB) | **La página oficial devuelve el reto JavaScript y no se pudo leer.** Resultados de búsqueda de terceros y publicaciones de Binance Square indican 0,100 % maker y 0,100 % taker para usuario estándar y hasta 25 % de descuento pagando en BNB (0,075 %). La FAQ de comisiones oficial leída muestra un `discount` de ejemplo de 0,25 con activo BNB, pero sus cifras son ficticias | No verificado |
| Mecánica de funding de perpetuos | Páginas oficiales detrás del reto JavaScript, sin acceso. Según el buscador (no abierto): pago cada 8 h (00:00, 08:00, 16:00 UTC) por defecto, componente de interés fijo 0,03 % diario (0,01 % por intervalo), topes por contrato (mencionan ±3 % para contratos con apalancamiento máximo ≤25x y ±0,3 % para BTCUSDT en un aviso de 2025) y paso a intervalos de 4 h o 1 h si se toca el tope. La referencia para valores actuales sería `GET /fapi/v1/fundingInfo` (host `fapi.binance.com` bloqueado por el proxy) | No verificado |
| Contratos sobre plata (XAG) | Según el buscador, Binance lanzó en enero de 2026 perpetuos «TradFi» XAUUSDT y XAGUSDT, liquidados en USDT, 24/7, hasta 50x, en futuros USDⓈ-M, sin propiedad del subyacente; la plata no está en el spot (coherente con `docs/backtesting.md`). Noticias de terceros, no el anuncio oficial | No verificado |

## 6. Estado en el repo por familia

Fuente: `docs/backtesting.md` y `docs/architecture.md`. Solo se copian cifras que aparecen allí.

| Familia | Hipótesis | Funciona en (hipótesis) | Falla en (hipótesis) | Evidencia (ver sección 2) | Estado en el repo |
| --- | --- | --- | --- | --- | --- |
| Cruce de medias | Persistencia | Tendencia | Lateral | Reglas clásicas: mixta (Park-Irwin, Brock et al., abstracts); costes bajos la anulan en el Dow Jones (Bajgrowicz-Scaillet, abstract); Bitcoin: sin predictibilidad fuera de muestra (Hudson-Urquhart, abstract) | Implementada (`sma-cross`); sin resultado documentado en `docs/backtesting.md` |
| Donchian | Ruptura | Tendencia | Lateral | Ruptura de rango destacada en Gerritsen et al. (abstract); Hudson-Urquhart (abstract) cubre cinco clases de reglas | No implementada |
| Ichimoku | Tendencia compuesta | Tendencia | Lateral | Deng et al. (abstract): inconsistente entre subperiodos en índices y divisas; sin estudio en cripto | Implementada. Diario BTC/ETH: BTC 2017-09→2020-02 +33,6 % frente a +10,8 % de comprar y mantener (caída máx. 66,7 % frente a 83,2 %); BTC 2020-03→2026-11 +848,9 % frente a +514,5 %; ETH 2017-09→2020-02 +106,4 % frente a −34,6 %, **no confirmada**; ETH 2020-03→2026-11 +942,8 % frente a +702,9 %. Criterio y limitaciones en `docs/backtesting.md` |
| RSI / Bollinger | Reversión | Rango | Tendencia | No encontrada en lo leído (la afirmación de la primera versión sobre Gerritsen et al. se retiró) | No implementadas |
| Momentum (series y transversal) | Persistencia | Tendencia / universo amplio | Giros | Series temporales: Moskowitz et al. (abstract) en futuros, matizado por Kim et al.; transversal en cripto: Liu-Tsyvinski-Wu (parte), solo monedas grandes y sin costes | No implementado; el transversal exige más activos de los que hay |
| Ruptura de volatilidad | Expansión tras compresión | Arranque de tendencia | Lateral | No encontrada | No implementada |
| Filtro ADX | Operar solo con tendencia | Tendencia | Retraso | No encontrada | Implementado (`--adx-min`, `--adx-period`), sin resultado documentado |
| Stop ATR | Salida según volatilidad | Cualquiera | Huecos | No encontrada | Implementado (`--trailing-atr`, `--atr-period`), sin resultado documentado |
| Dimensionado | Riesgo constante / Kelly | Con volatilidad estable | Volatilidad que salta | Moreira-Muir (acciones y divisas, no cripto) y Kim et al. | Solo `--position-size` fijo; no hay volatility targeting ni Kelly |
| Cortos | Beneficiarse de caídas | Mercados bajistas | Subidas | No encontrada | Implementados a 1x (`--short`, `--funding-rate`); `docs/backtesting.md` los califica de «cota optimista» |

## 7. Implicaciones para megamind

Prioridad 1 (barato, protege todo lo demás):

1. **Contar las pruebas.** Anotar cuántas estrategias, variantes y timeframes se han probado sobre cada tramo. Sin ese número no se puede ajustar nada por pruebas múltiples. Hoy `docs/backtesting.md` reconoce la selección pero no la cifra.
2. **Reservar un tramo que no se toque.** Los tramos de 2017-2020 son lo único no visto al elegir Ichimoku (según `docs/backtesting.md`); no usarlos para ajustar más. Lo que venga después debería evaluarse en datos que aún no existen (paper trading en el testnet de spot).
3. **Medir con costes realistas.** Leer la comisión real de la cuenta con `GET /api/v3/account/commission` en el testnet y barrer `--fee` (0,1 %, 0,075 % y más alto) para ver cuánto aguanta cada resultado.

Prioridad 2 (diseñar):

4. **Evaluar cada candidata en el tramo fuera de muestra y exigir que se sostenga ahí.** El aviso viene de Hudson-Urquhart (abstract): la predictibilidad de Bitcoin que se ve en muestra no apareció fuera de muestra en su estudio. El caso de Ichimoku en ETH 2017-2020 ya apunta en la misma dirección.
5. **Una familia de tendencia más sencilla como control**, por ejemplo canales de Donchian: pocas decisiones, parámetros fijados a priori. Sirve para ver si la ventaja de Ichimoku viene de Ichimoku o de «seguir la tendencia».
6. **Dimensionado por volatilidad** (volatility targeting) frente al tamaño fijo, como mejora de riesgo y no de rentabilidad; medir con caída máxima. Kim et al. (abstract) advierten de que gran parte del atractivo del momentum en futuros puede venir del escalado por volatilidad y no de la señal: conviene medir ambas cosas por separado.
7. **Reportar más que rentabilidad:** número de operaciones, rentabilidad media por operación frente a coste por operación, Sharpe y su incertidumbre.

Prioridad 3 (después):

8. Implementar las métricas ajustadas (Deflated Sharpe, PBO) cuando haya 3+ estrategias comparables (coherente con «Optimización de parámetros» en `docs/architecture.md`), tras leer los papers.
9. Perpetuos con funding variable y XAG: solo cuando se verifique la documentación oficial (hoy ilegible por el reto JavaScript); el modelo actual usa una tasa constante.

Qué no hacer por ahora:

- **No ir a ventanas cortas** (minutos o segundos): el backtester no tiene libro de órdenes ni spread, no hay evidencia leída que lo respalde y los dos preprints leídos (Rozario et al.; Kurth et al.) apuntan en contra.
- **No optimizar parámetros** sobre BTC 2020-2026 mientras no se cuente el número de pruebas.
- **No momentum transversal** con solo BTC y ETH.

## 8. No verificado / pendiente

- **Hurst, Ooi, Pedersen (2017):** no abierto (ni abstract). Solo descripciones de terceros.
- **Texto completo de la mayoría de los papers clásicos** (Brock et al., Park-Irwin, Moskowitz et al., Kim et al., Bajgrowicz-Scaillet, Gerritsen et al., Hudson-Urquhart, Deng et al., Jegadeesh-Titman): solo abstract. Hay que leer, sobre todo, cómo Hudson-Urquhart definen el periodo fuera de muestra y los costes.
- **PBO, Deflated Sharpe, White, Hansen, Harvey-Liu (2015, «Backtesting»):** no leídos; el «descuento del 50 %» de Harvey-Liu quedó sin verificar.
- **Versiones publicadas** de Liu-Tsyvinski-Wu (leí la versión NBER de 2019) y de Harvey-Liu-Zhu (leí la de NBER de 2014): puede haber cambios.
- **Definiciones y parámetros de la sección 1** (Wilder, Donchian, Hosoda, Bollinger, LeBeau, Kelly): de memoria, sin fuente abierta (excepto el 9/26/52 de Ichimoku, que Deng et al. confirman como «default parameter setting» en su abstract). Los años (Wilder 1978, Kelly 1956) no se contrastaron.
- **Binance, página oficial:** tarifas spot, descuento BNB, funding y topes, contratos XAG/XAU. Las páginas devuelven un reto JavaScript del WAF y no se pueden leer sin navegador.
- **Intradía:** no hay estudio leído que lo respalde en cripto; sí dos preprints en contra (sección 3).
- **Estudios de Ichimoku en cripto:** no encontrados.
- **Costes reales BTC/ETH spot** (spread, deslizamiento): no medidos.

## 9. Fuentes

Columna «Lectura»: entera, en parte, solo abstract o no abierta. Para las fuentes RePEc, el abstract se leyó en la página de IDEAS, que además enlaza el texto del editor (no accesible aquí).

### Leídas

| # | Fuente | Lectura |
| --- | --- | --- |
| 1 | Binance, *Market Data Only URLs*. https://raw.githubusercontent.com/binance/binance-spot-api-docs/master/faqs/market_data_only.md | Entera |
| 2 | Binance, *Spot API REST* (`rest-api.md`). https://raw.githubusercontent.com/binance/binance-spot-api-docs/master/rest-api.md | En parte (límites de IP, `exchangeInfo`, `klines`, `depth`, comisión de órdenes de prueba) |
| 3 | Binance, *Commission Rates* (`faqs/commission_faq.md`). https://raw.githubusercontent.com/binance/binance-spot-api-docs/master/faqs/commission_faq.md | En parte (primeras secciones) |
| 4 | Binance, *Testnet General Info* (`testnet/general-info.md`). https://raw.githubusercontent.com/binance/binance-spot-api-docs/master/testnet/general-info.md | En parte (URLs, restricciones, reinicios) |
| 5 | Binance, *CHANGELOG for Binance SPOT Testnet*. https://raw.githubusercontent.com/binance/binance-spot-api-docs/master/testnet/CHANGELOG.md | En parte (primeras entradas, hasta 2026-12-11) |
| 6 | `data-api.binance.vision`, respuestas reales a `exchangeInfo` y `klines`, 2026-12-11 (medición, no documentación) | Medición |
| 7 | Binance, *binance-public-data* README. https://raw.githubusercontent.com/binance/binance-public-data/master/README.md | En parte |
| 8 | Repo megamind: `docs/backtesting.md`, `docs/architecture.md`, `docs/good-practices.md` | Entera |
| 9 | Rozario, Holt, West, Ng (2020). «A Decade of Evidence of Trend Following Investing in Cryptocurrencies». arXiv:2009.12155 (preprint). https://arxiv.org/abs/2009.12155 | Casi entera (texto principal; sin los apéndices de figuras) |
| 10 | Kurth, Eisler, Rej, Bouchaud (2026). «Is Trend Still Your Friend? A Microstructural Account of the Demise of Short-Term Trend-Following». arXiv:2607.01550 (preprint). https://arxiv.org/abs/2607.01550 | Abstract e introducción |
| 11 | Liu, Tsyvinski, Wu (2019). «Common Risk Factors in Cryptocurrency». NBER WP 25882. https://www.nber.org/papers/w25882 (publicado en *J. Finance* 77(2), 2022) | En parte (abstract, introducción, datos, resultados de momentum) |
| 12 | Harvey, Liu, Zhu (2014). «... and the Cross-Section of Expected Returns». NBER WP 20592. https://www.nber.org/papers/w20592 (publicado en *Rev. Financial Studies* 29(1), 2016) | En parte (abstract, introducción, marco de pruebas múltiples) |
| 13 | Moreira, Muir (2016). «Volatility Managed Portfolios». NBER WP 22208. https://www.nber.org/papers/w22208 (publicado en *J. Finance* 72(4), 2017) | Abstract y sección 3.2 (costes) |

### Solo abstract (RePEc/IDEAS)

| # | Fuente | Lectura |
| --- | --- | --- |
| 14 | Brock, Lakonishok, LeBaron (1992). «Simple Technical Trading Rules and the Stochastic Properties of Stock Returns». *J. Finance* 47(5), 1731-1764. https://ideas.repec.org/a/bla/jfinan/v47y1992i5p1731-64.html | Solo abstract |
| 15 | Park, Irwin (2007). «What Do We Know About the Profitability of Technical Analysis?». *J. Economic Surveys* 21(4), 786-826. https://ideas.repec.org/a/bla/jecsur/v21y2007i4p786-826.html | Solo abstract |
| 16 | Bajgrowicz, Scaillet (2012). «Technical trading revisited: False discoveries, persistence tests, and transaction costs». *J. Financial Economics* 106(3), 473-491. https://ideas.repec.org/a/eee/jfinec/v106y2012i3p473-491.html | Solo abstract |
| 17 | Moskowitz, Ooi, Pedersen (2012). «Time series momentum». *J. Financial Economics* 104(2), 228-250. https://ideas.repec.org/a/eee/jfinec/v104y2012i2p228-250.html | Solo abstract |
| 18 | Kim, Tse, Wald (2016). «Time series momentum and volatility scaling». *J. Financial Markets* 30, 103-124. https://ideas.repec.org/a/eee/finmar/v30y2016icp103-124.html | Solo abstract |
| 19 | Gerritsen, Bouri, Ramezanifar, Roubaud (2020). «The profitability of technical trading rules in the Bitcoin market». *Finance Research Letters* 34. https://ideas.repec.org/a/eee/finlet/v34y2020ics1544612319303770.html | Solo abstract |
| 20 | Hudson, Urquhart (2021). «Technical trading and cryptocurrencies». *Annals of Operations Research* 297(1), 191-220. https://ideas.repec.org/a/spr/annopr/v297y2021i1d10.1007_s10479-019-03357-1.html | Solo abstract |
| 21 | Deng, Yu, Wei, Yang, Shimada (2021). «The profitability of Ichimoku Kinkohyo based trading rules in stock markets and FX markets». *Int. J. Finance & Economics* 26(4), 5321-5336. https://ideas.repec.org/a/wly/ijfiec/v26y2021i4p5321-5336.html | Solo abstract |
| 22 | Jegadeesh, Titman (1993). «Returns to Buying Winners and Selling Losers: Implications for Stock Market Efficiency». *J. Finance* 48(1), 65-91. https://ideas.repec.org/a/bla/jfinan/v48y1993i1p65-91.html | Solo abstract |
| 23 | White (2000). «A Reality Check for Data Snooping». *Econometrica* 68(5), 1097-1126. https://ideas.repec.org/a/ecm/emetrp/v68y2000i5p1097-1126.html | Solo registro (sin abstract) |

### No abiertas (solo citas en resultados de búsqueda o en otros papers)

24. Hurst, Ooi, Pedersen (2017). «A Century of Evidence on Trend-Following Investing». *J. Portfolio Management* 44(1), 15-29.
25. Bailey, Borwein, López de Prado, Zhu (2017). «The Probability of Backtest Overfitting». *J. Computational Finance* 20(4).
26. Bailey, López de Prado (2014). «The Deflated Sharpe Ratio». *J. Portfolio Management* 40(5), 94-107.
27. Hansen (2005). «A Test for Superior Predictive Ability». *J. Business & Economic Statistics* 23(4), 365-380.
28. Harvey, Liu (2015). «Backtesting». *J. Portfolio Management*.
29. Makarov, Schoar (2020), JFE 135(2); Easley, O'Hara, Yang, Zhang (2024), SSRN 4814346.
30. Binance: tarifas, funding rates FAQ, anuncio de TradFi Perps (visto como noticia de terceros, p. ej. The Block). Páginas detrás del reto JavaScript.

### Acceso

Permitidos y usados: `raw.githubusercontent.com`, `data-api.binance.vision`, `arxiv.org`, `www.nber.org`, `ideas.repec.org`. Sin lectura posible: `www.binance.com` y `developers.binance.com` (reto JavaScript, HTTP 202), `papers.ssrn.com` (403 de SSRN). En la primera pasada, antes de permitir los hosts anteriores, estaban bloqueados por el proxy también (no se han vuelto a probar): `www.aqr.com`, `doi.org`, `api.crossref.org`, `fapi.binance.com`, `data.binance.vision`, `testnet.binance.vision`, `api.binance.vision`, `en.wikipedia.org`, `www.jstor.org`, `onlinelibrary.wiley.com`, `academic.oup.com`, `www.sciencedirect.com`, `core.ac.uk`, `www.researchgate.net`, `scholar.google.com`. `api.binance.com` responde 451.
