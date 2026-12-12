# Investigación: tendencia multi-horizonte, volatility targeting y validación estadística

Consultado el **2026-12-11**. Segunda ronda, complementa [`investigacion-estrategias.md`](investigacion-estrategias.md). Objetivo: saber cómo se construye en la práctica un ensemble de tendencia dimensionado por volatilidad, qué evidencia hay de que mejore algo, cómo validarlo con pocos datos, y proponer un diseño pequeño.

## Aviso de alcance (leer primero)

- **Solo se pudo leer texto completo en `arxiv.org` y `www.nber.org`.** Los papers de referencia del tema (Hurst-Ooi-Pedersen 2017, Baltas-Kosowski, Harvey et al. 2018 sobre vol targeting, Bailey-López de Prado 2014, Bailey et al. sobre PBO, Harvey-Liu 2015, White 2000, Hansen 2005) están en SSRN, AQR o editoriales: **no accesibles y no leídos**. La página de IDEAS de Moreira-Muir (J. Finance) no trae abstract.
- Por eso **las fórmulas de Deflated Sharpe y de tiempo mínimo de muestra vienen de transcripciones en artículos arXiv leídos**, no del original. Lo digo en cada caso.
- Las descripciones de Moskowitz-Ooi-Pedersen 2012 y de Baz et al. 2015 vienen de un tercero (Lim-Zohren-Roberts), no de los originales.
- La búsqueda en arXiv no encontró ningún estudio serio de volatility targeting sobre BTC (ver 2).

Niveles: **Sólida** (varias fuentes leídas coinciden, o dato primario leído), **Un estudio dice**, **Convención**, **No verificado**. **Criterio propio** marca lo que es mío y no resultado de fuentes.

## 1. Fuentes y nivel de lectura

| # | Fuente | Lectura |
| --- | --- | --- |
| A | Moreira, Muir (2016). «Volatility Managed Portfolios». NBER WP 22208 (publicado en *J. Finance* 72(4), 2017). https://www.nber.org/papers/w22208 (PDF leído) | En parte: abstract, introducción, secciones 2, 3.1 y 3.2 y la parte de restricciones de apalancamiento; no los apéndices |
| B | Lim, Zohren, Roberts (2019). «Enhancing Time Series Momentum Strategies Using Deep Neural Networks». arXiv:1904.04912 | En parte: introducción, reglas estándar (sección III-A), resultados de los Exhibits 2-3; no el detalle de las redes |
| C | Sepp, Lucic (2026). «The Science and Practice of Trend-Following Systems». arXiv:2607.19497 (preprint) | En parte: abstract, introducción, secciones 2-4.1, 7.1-7.3 y conclusiones; no las demostraciones ni los apéndices |
| D | Lempérière, Deremble, Seager, Potters, Bouchaud (2014). «Two centuries of trend following». arXiv:1404.3274 | En parte: abstract, sección 2.1, tablas 1-3, secciones 4.3-4.4 |
| E | Bianco, Bernardi (2022, v2 2026). «Flexible variational approximations for stochastic volatility-managed portfolios». arXiv:2212.07288 | En parte: abstract, introducción, definición de cartera gestionada por volatilidad y resultados netos de costes |
| F | Gençaya (2026). «What survives honest evaluation? Leakage-safe, search-aware assessment of LLM-driven trading strategy discovery». arXiv:2608.27734 (preprint) | En parte: secciones 3.4, 4.1 y 4.2 (fórmulas) |
| G | Santoni, Jouanne, Scullin (2026). «Equity Strategy Backtesting: Luck or Edge? The MinervaScore...». arXiv:2608.23808 (preprint) | En parte: secciones 3 y 4.1 |
| H | Gençay (2026). «Can a search hold its own bar? In-loop deflation and its exploits...». arXiv:2611.14539 (preprint) | En parte: trabajos relacionados y la ecuación 1 |
| I | Pav (2026). «Post-Selection Estimation of Sharpe Ratios». arXiv:2606.01650 (preprint) | En parte: abstract y sección 2 |
| J | Rozario, Holt, West, Ng (2020). arXiv:2009.12155 (ya usada en el documento anterior) | En parte: se releyeron secciones 2-3 y conclusiones |
| K | Bui, Nguyen (2026). «Systematic Trend-Following with Adaptive Portfolio Construction...». arXiv:2602.11708 (preprint) | En parte: abstract, método y tabla 1 |
| L | Nguyen (2025). «Talyxion: From Speculation to Optimization in Risk Managed Crypto Portfolio Allocation». arXiv:2511.13239 (preprint) | Solo abstract e introducción |
| M | Harvey, Liu, Zhu (2014), NBER 20592; Kim, Tse, Wald (2016); Moskowitz et al. (2012) | Ya citadas en `investigacion-estrategias.md`: lectura en parte / solo abstract allí; **no se releyeron aquí** |
| N | Hurst-Ooi-Pedersen (2017); Baltas-Kosowski; Harvey et al. (2018) «The impact of volatility targeting»; Baz et al. (2015); Cederburg et al. (2020); Bailey-López de Prado (2014); Bailey et al. (PBO); Harvey-Liu (2015); White (2000); Hansen (2005); Ledoit-Wolf (2008) | **No leídas.** Solo se las conoce porque las citan A-I |

Los preprints B-L no están revisados por pares (arXiv); A es un working paper de NBER con versión publicada.

## 2. Preguntas

### 2.1 Cómo se construye un ensemble de tendencia

Todo lo siguiente es descripción de lo que dicen las fuentes leídas, sobre **futuros y renta variable, no cripto**.

- **Regla original de series temporales (MOP 2012), según B (de segunda mano).** Señal = signo del retorno de los últimos 252 días; posición = señal × (σ_tgt / σ_t), con σ_tgt = 15 % anual y σ_t = desviación típica exponencial de los retornos diarios con span de 60 días. Es binaria en la señal y continua en el tamaño por volatilidad. Un estudio descrito por un tercero.
- **Regla de Baz et al. 2015, según B (de segunda mano).** MACD de medias exponenciales dividido por la desviación típica de precios a 63 días, y esa cantidad normalizada otra vez por su desviación a 252 días. Se promedian **tres** pares de escalas, `S ∈ {8, 16, 32}` y `L ∈ {24, 48, 96}`, con pesos iguales. El tamaño pasa por φ(y) = y·exp(−y²/4)/0.89, que crece con la señal y la **reduce cuando es extrema**. Lo dicen B; el original no está leído.
- **Sepp-Lucic (C), futuros desde 1997.** Tres implementaciones: «europea» (pesos continuos por filtro EWMA de retornos normalizados por volatilidad), «americana» (rupturas con tamaño binario) y TSMOM (suma normalizada de signos de retornos normalizados). Peso europeo, transcrito:

  ```
  wt = St · wt^vt,   wt^vt = σtarget / (√a · σt)        (ec. 4.2)
  ```

  con `a = 260`. Dicen que el objetivo de esa normalización **«no es gestión de riesgo»** sino obtener retornos normalizados para la señal. Para la comparación fijan filtros largo/corto de 250 y 20 días **tras mirar una rejilla de 64 configuraciones por sistema**; avisan de que «el máximo de la rejilla sobrestima el valor fuera de muestra» y leen la rejilla como sensibilidad, no como selección. Notan que en la práctica se ponen suelos a la volatilidad porque los pesos se disparan con volatilidad baja, y que «es beneficioso introducir reglas de discretización» (el sistema binario tiene ~50 % menos de rotación).
- **Pesos y horizontes.** En B (Baz) el ensemble es una **media simple de tres señales de escalas distintas**; la TSMOM de C suma signos de `M` bloques de `L` días (mismo horizonte, no escalas distintas). Ninguna fuente leída compara esquemas de pesos distintos: **No verificado** que haya un esquema mejor que pesos iguales.
- **Qué horizonte.** D (futuros, 4 sectores, desde 1960): con señal `(p − EMA_n)/σ_n` y posición `sign × 1/σ`, el Sharpe de la cartera diversificada es casi plano entre n = 2 y 10 meses (0,76-0,83; t entre 5,6 y 6,1), y baja para n = 15 y 20 meses (0,65 y 0,57). Concluyen que las **tendencias largas no muestran degradación** y las muy cortas (≈3 días) **se han marchitado desde 1990**. Un estudio dice, con datos de 60 años y 4 sectores; es la base de usar una familia de horizontes en vez de uno solo (**criterio propio** la inferencia de usar varios).
- **Continua frente a binaria.** C: tras costes y comisiones (2/20), 1999-2026, los Sharpe son 0,47 (europea), 0,50 (americana) y 0,55 (TSMOM) frente a 0,47 del índice SG Trend; el test de Ledoit-Wolf **no rechaza** la igualdad (p entre 0,62 y 0,96). Un estudio dice: no hay ganador claro entre continua y binaria. B no compara limpiamente continuo y binario (su «sgn» tiene Sharpe bruto 1,19 frente a 0,98 de MACD, sin costes, con 88 futuros 1995-2015).
- **Cripto.** J (BTC 2011-2019) usa solo SMA/EMA con **parámetros reoptimizados cada año**, sin ensemble ni tamaño por volatilidad, y concluye que con un año de entrenamiento no hay Sharpe predecible; observa que medias de unos 10 y 40 días rinden de forma consistente con Sharpe 0,5-1,5 «con un año perdedor», y que no hay tendencia rentable intradía. K reporta Sharpe 2,41 en 150+ pares 2022-2024 con parámetros optimizados cada mes; L un Sharpe de 5,72 en **30 días** reales. Ambos son preprints con resultados extraordinarios, parámetros reajustados constantemente y sin control de pruebas múltiples: **no los uso como evidencia**. K y L son del mismo grupo (Talyxion, Hanoi): K tiene la afiliación Talyxion Research y L es el preprint de Talyxion. No son dos fuentes independientes.

### 2.2 Volatility targeting: ¿mejora el Sharpe o solo reduce la caída?

- **A (Moreira-Muir).** Cartera gestionada = `fσ_{t+1} = (c / σ̂²_t(f)) · f_{t+1}`, con σ̂² la varianza realizada del mes anterior y `c` elegida para igualar la desviación típica del activo sin gestionar. Resultado del texto: mercado de EE. UU. 1926-2015, alfa del 4,86-4,9 % anual y «un aumento del 25 % del Sharpe de comprar y mantener»; también sube el Sharpe en valor, momentum, rentabilidad, inversión y carry de divisas. Explican que el Sharpe sube porque los cambios de volatilidad **no vienen acompañados de cambios proporcionales del retorno esperado**. Matices leídos: (i) **`c` se calcula con la muestra completa** (dicen que no afecta al Sharpe); (ii) con volatilidad constante la estrategia sería idéntica a comprar y mantener y el alfa sería cero, y el subperiodo 1956-1985, con menos variación de volatilidad, tiene alfas más débiles; (iii) sobreviven a costes de 1 y 10 pb (más 4 pb en alta volatilidad) y a topes de apalancamiento de 1 y 1,5, con menos alfa. Un estudio dice; solo renta variable y carry, no cripto.
- **E (Bianco-Bernardi).** Con volatilidad realizada del mes anterior, el coste de operación y el apalancamiento extremo borran el beneficio en muchas carteras: en su tabla de 24 estrategias las diferencias de Sharpe frente al original son «predominantemente negativas» para las versiones con varianza realizada, y solo su método suavizado acaba con mejoras netas en 10 de 24. Un estudio dice, en factores de renta variable. Supone un coste de 50 pb proporcional al cambio mensual de peso (sigue a Wang y Yan 2021), frente a los 1-10 pb de A: sus cifras netas no son comparables. Citan, sin que yo lo haya leído, a Cederburg et al. (2020) para topes de apalancamiento.
- **C.** Dicen que el objetivo en tendencia es normalizar, no gestionar riesgo, y que el targeting a nivel de cartera **reduciría la asimetría positiva** de los retornos de tendencia.
- **Resumen.** Con A y E hay resultados opuestos según cómo se implemente (varianza realizada simple frente a suavizada, con o sin costes y tope de apalancamiento). No hay en lo leído un resultado que diga «el vol targeting mejora el Sharpe» en general. Por separado: que la exposición baja cuando sube la volatilidad es la propia fórmula de A (**Sólida**, dato primario leído); que solo mejora el Sharpe si el retorno esperado no sube en proporción a la volatilidad es lo que dice A (**Un estudio dice**); que reduzca la caída máxima en BTC **no está verificado por ninguna fuente leída** (**No verificado**).
- **Cripto/BTC.** Entre las fuentes leídas **no hay ningún estudio de vol targeting en BTC**; solo K y L se acercan, y están descartados arriba (K compara una TSMOM con escalado por volatilidad, Sharpe 1,83, frente a otras sin escalar, 0,65 y 0,54, con costes y optimización propias; no lo elevo a evidencia). **No verificado** para BTC.

### 2.3 Validación: fórmulas y criterios concretos

Transcritas literalmente del artículo que las reproduce. **Ninguna es la fuente original** (Bailey y López de Prado no se pudieron leer). Que tres artículos leídos (F, H, I) escriban la misma forma de la esperanza del máximo es la única comprobación cruzada que tengo.

**Probabilistic Sharpe Ratio y Deflated Sharpe Ratio** (F, ecs. 1-2, que atribuye a Bailey y López de Prado 2014):

```
PSR(SR*) = Φ( (SR̂ − SR*) · √(T − 1) / √( 1 − γ3·SR̂ + ((γ4 − 1)/4)·SR̂² ) )

DSR = PSR(SR*0),   SR*0 = √V · [ (1 − γ) · Φ⁻¹(1 − 1/N) + γ · Φ⁻¹(1 − 1/(N·e)) ]
```

SR̂ es el Sharpe **por observación** (diario si los datos son diarios, no anualizado), T el número de observaciones, γ3 la asimetría, γ4 la curtosis (3 en una normal), N el número de pruebas, V la **varianza de los Sharpe de las pruebas** y γ ≈ 0,5772 la constante de Euler-Mascheroni. H (ec. 1) y I (ec. 5) escriben el mismo término `(1−γ)Φ⁻¹(1−1/N) + γΦ⁻¹(1−1/(Ne))` como esperanza del máximo de N normales. Interpretación (de F y H): DSR es la probabilidad de que el Sharpe verdadero supere lo que la suerte de elegir el mejor de N intentos daría.

**Tiempo mínimo de muestra** (G, ec. 1, atribuida a Bailey y López de Prado):

```
MinTRL = 1 + [ 1 − γ3·SR + ((γ4 − 1)/4)·SR² ] · ( Φ⁻¹(1 − α) / SR )²
```

con SR por observación, α = 0,05. G aclara que **no depende de N**: solo dice cuánto hay que observar para que un Sharpe sea distinto de cero, sin corregir por pruebas múltiples. La corrección por N la da el DSR.

**PBO** (F, sección 4.2, que atribuye a Bailey et al. 2014): se divide la ventana en `S` bloques (F usa S = 16); para cada una de las `C(S, S/2)` combinaciones dentro/fuera de muestra se mira el rango fuera de muestra ω del mejor candidato dentro de muestra, `λ = ln(ω/(1−ω))`, y `PBO = P(λ ≤ 0)`: probabilidad de que el ganador en muestra quede por debajo de la mediana fuera de muestra. Descripción coherente con la de G.

**Familiares (White, Hansen).** G dice que el SPA de Hansen «extiende el Reality Check de White con una corrección menos conservadora»; I dice que White propuso el bootstrap y Hansen lo mejoró. Es todo lo que sé de ellos por fuentes leídas: **no tengo su fórmula ni su estadístico**. Harvey-Liu 2015: solo sé por G que propone un «recorte no lineal» alternativo al DSR; **sin fórmula**.

**Umbrales usados por otros.** G exige DSR ≥ 0,95, PBO ≤ 0,50 y SPA ≤ 0,10 (más MinTRL y un criterio de regímenes propio). Son **sus** puertas, no un estándar de Bailey ni de nadie. H propone un **suelo de varianza fijado de antemano** (`V_floor`) porque candidatos casi duplicados reducen V y bajan la vara de medir sin que haya menos suerte («dilución de la varianza», que H demuestra analíticamente). Harvey-Liu-Zhu: t > 3,0 para factores nuevos (de `investigacion-estrategias.md`, leído en parte allí).

**Cómo aplicarlo a nuestro caso (criterio propio).**

- **Implementable hoy.** PSR, DSR y MinTRL son fórmulas cerradas: unas 20 líneas con `statistics.NormalDist` (biblioteca estándar, sin dependencias nuevas) y la asimetría y curtosis de los retornos diarios de la curva de equity. Pertenecen al dominio puro y se testean con valores calculados a mano. Aun así, **conviene contrastar la implementación con el artículo original** antes de usarla para decidir nada, porque aquí solo tengo transcripciones de terceros.
- **Qué N usar.** Contar **todas** las variantes y timeframes probados sobre esos datos, no solo las de esta estrategia (Ichimoku, SMA-cross, ADX, cortos, variantes de `--stop-loss`...). Hoy `docs/backtesting.md` reconoce la selección pero no la cifra. G estima un N **efectivo** descorrelacionando los vectores de parámetros por autovalores; con pocas variantes muy parecidas no merece la pena, pero sí explica por qué N bruto sobreestima.
- **Con pocas variantes la corrección es pequeña, y eso es información.** Cálculo mío con la fórmula de arriba, suponiendo una desviación típica **entre pruebas** de 0,3 en Sharpe anual (supuesto que no he medido): N = 3 → SR*0 ≈ 0,26; N = 5 → 0,36; N = 10 → 0,47; N = 20 → 0,57. Es decir, probar 6 variantes sube la vara en torno a 0,4 de Sharpe anual: no es nada frente al error de estimación de la sección siguiente. Esos SR*0 están en **Sharpe anual**, porque V = 0,3² se supone en esa unidad. La fórmula de arriba usa SR̂ por observación: para usarla con retornos diarios, SR*0 se divide por √365 y V por 365 (conversión mía).
- **PBO y SPA: no merecen la pena con 3-6 variantes.** PBO necesita una matriz de muchos candidatos para que el ranking fuera de muestra sea informativo (F la usa con la bitácora completa de una búsqueda); SPA/Reality Check exige leer y programar el bootstrap. Prioridad baja, tras leer los originales.
- **Lo que sí vale con pocos datos** es lo que A/C/E ya hacen: fijar parámetros antes, tratar la rejilla como análisis de sensibilidad y no como selección (C), y exigir que el resultado aguante en todas las celdas.

### 2.4 Cuántos datos hacen falta para distinguir habilidad de suerte

- **D:** el estadístico t de un P&L es **Sharpe anualizado × √(años)** (lo escriben así). Típico de lo que se ve: un Sharpe de 0,8 con 60 años da t = 0,8 · √60 ≈ 6,2. Una **estrategia con Sharpe por debajo de 0,8 tiene drawdowns largos**: dicen que el drawdown típico dura `1/S²` años (2 años con Sharpe 0,7, y 4 «no son excepcionales»). Un estudio dice.
- **I:** los backtests habituales duran de 1 a 10 años (250 a 2.500 días) y el ruido en el Sharpe estimado ronda `n^(−1/2)` en unidades diarias. Convertido a anual, **error estándar ≈ 1/√años** (conversión mía, bajo retornos independientes): con 9 años de BTC, ≈ 0,33.
- **Cuentas mías con esas relaciones** (no aparecen en ninguna fuente; supone retornos independientes y normales; MinTRL con α = 0,05 de una cola y datos diarios de 365 días):

  | Sharpe anual | Años para t = 2 | Años para t = 3 | MinTRL (normal) |
  | --- | --- | --- | --- |
  | 0,5 | 16 | 36 | ≈ 10,8 años |
  | 0,8 | 6,3 | 14 | ≈ 4,2 años |
  | 1,0 | 4 | 9 | ≈ 2,7 años |
  | 1,5 | 1,8 | 4 | ≈ 1,2 años |

  Con BTC desde 2017 (~9 años), un Sharpe de **0,67** es lo mínimo para llegar a t = 2 **sin** corregir por pruebas, y 1,0 para t = 3. Dicho de otro modo: un Sharpe de 0,5 en BTC **no se puede distinguir de la suerte** con la historia disponible, ni con una sola variante. BTC y ETH están muy correlacionados (`docs/backtesting.md`), así que no suman muestras independientes.
- **Por operaciones (aritmética mía).** Con `n` operaciones independientes, t = (media/desviación típica por operación)·√n. Con n = 16 hace falta una media de **medio desvío típico** por operación para t = 2; con n = 9, dos tercios. Las operaciones de tendencia son pocas, grandes y asimétricas, así que la media está dominada por una o dos operaciones: **9-26 operaciones no bastan para concluir nada estadístico**; sirven para descartar (una media negativa sí informa) y para describir.
- **Ninguna fuente leída da un número mínimo de operaciones** para distinguir habilidad de suerte. **No verificado.**

## 3. Propuesta: tendencia multi-horizonte con tamaño por volatilidad (criterio propio)

Todo lo de esta sección es **diseño mío**; las fuentes solo respaldan las piezas indicadas.

**Hipótesis.** (a) BTC diario tiene persistencia a horizontes de semanas a meses; (b) votar entre varios horizontes reduce la dependencia de un solo parámetro; (c) escalar por volatilidad recorta exposición en turbulencia y, si algo mejora, es la caída máxima. Respaldo parcial y de otros mercados: D (horizontes largos estables, cortos degradados), J (medias de ~10 y ~40 días en BTC), C y B (ensembles de escalas). Respaldo para (c) en cripto: **ninguno**.

**Diseño mínimo.**

- **Datos y marco.** BTCUSDT diario (y ETH como réplica no independiente), mismos tramos que `docs/backtesting.md`: 2017-09 → 2020-02 y 2020-03 → 2026-11, comisión 0,1 %, caja 10.000, solo largos, ejecución a la apertura siguiente.
- **Señal.** Para cada horizonte `L ∈ {20, 50, 100, 200}` días, `s_L = 1` si el cierre está por encima de su SMA de `L`, si no `0`. Exposición de tendencia `E = media de las s_L ∈ {0; 0,25; 0,5; 0,75; 1}`. Pesos iguales (ninguna fuente leída prueba otro esquema, ver 2.1). Los horizontes son aproximadamente una duplicación geométrica, **elegidos a priori y no ajustados**.
- **Tamaño.** `w = E · min(1, σ_obj / σ̂)`, con `σ̂` la desviación típica exponencial (span 60 días, como en B) de los retornos diarios anualizada con √365 y `σ_obj = 40 %` anual. Con tope 1 (sin apalancamiento: el backtester no lo modela) el escalado **solo reduce**. El 40 % es **arbitrario**: no he medido la volatilidad de BTC aquí; hay que fijarlo antes de mirar resultados.
- **Rebalanceo.** Semanal y solo si `w` cambia ≥ 0,25 (la discretización que C recomienda), para limitar la rotación y los costes.
- **Prerrequisito de ingeniería.** El backtester actual solo tiene `BUY` con tamaño fijo, `SELL` y `HOLD`. Etapa 1 (ejecutable ya): votar con `E ≥ 0,5 → BUY`, `E < 0,5 → SELL` y tamaño fijo, **sin** vol targeting. Etapa 2: exposición variable, que es un cambio de dominio que se discute aparte.

**Criterios de aceptación, fijados antes de ejecutar** (los dos primeros son los del issue #29 para Ichimoku, para poder comparar):

1. La caída máxima es menor que la de comprar y mantener en cada tramo y activo.
2. En cada año completo en que comprar y mantener pierde, la estrategia pierde menos o gana.
3. Ambas condiciones se cumplen en **todas** las celdas de la sensibilidad y con comisión 0,1 % y 0,2 %.
4. Se reportan, sin que sean puerta: Sharpe, su error estándar aproximado (1/√años), DSR con N = número total de variantes probadas y suelo de varianza fijado antes, número de operaciones y media por operación frente al coste por operación.

Si falla alguna, el resultado es «no confirmada», como con ETH 2017-2020 en Ichimoku.

**Sensibilidad (todas se ejecutan, no se elige la mejor).** Conjuntos de horizontes `{10, 30, 60, 120}`, `{20, 50, 100, 200}` y `{30, 75, 150, 300}`; comisión 0,1 % y 0,2 %. Son 6 variantes; con las demás pruebas del repositorio sobre esos datos N será mayor.

**Controles** (para separar efectos, como avisa Kim-Tse-Wald en el abstract que cita el documento anterior): (a) la misma señal **sin** tamaño por volatilidad; (b) comprar y mantener **con** el mismo tamaño por volatilidad (aísla lo que aporta el escalado de lo que aporta la señal); (c) una SMA de 100 días sola (control del ensemble).

**Qué no podrá concluir esto.** Con ~9 años y 2 activos casi iguales, un resultado favorable da **«no refutada»**, no «demostrada» (2.4). La protección real son criterios fijados antes, la sensibilidad completa, la cuenta de pruebas y después paper trading en el testnet de spot con datos que aún no existen.

## 4. No verificado / pendiente

- Contenido de Hurst-Ooi-Pedersen 2017, Baltas-Kosowski, Moskowitz et al. 2012 y Baz et al. 2015 de primera mano; cómo construyen y ponderan sus señales. Lo dicho de MOP 2012 y Baz es de B.
- Si el vol targeting mejora Sharpe o caída máxima en BTC: ninguna fuente leída lo estudia.
- Fórmulas originales de DSR, MinTRL y PBO (SSRN no accesible): lo escrito es transcripción de F, G y H; falta contrastarlo con el original antes de implementar.
- Estadístico y procedimiento de White (Reality Check), Hansen (SPA) y el recorte de Harvey-Liu: solo descripciones de segunda mano.
- Cuántas operaciones hacen falta: ninguna fuente lo dice.
- Esquemas de pesos distintos de los iguales y señales binarias frente a continuas en cripto.
