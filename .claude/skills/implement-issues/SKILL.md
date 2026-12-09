---
name: implement-issues
description: Implementa issues de slice de megamind de punta a punta - las ordena por dependencias, orquesta un agente Haiku por issue en worktrees distintos, pide a un agente Sonnet nuevo y sin contexto que revise cada PR (bugs y convenciones del proyecto) y la mergea si la revisión sale limpia. Úsala cuando el usuario pida implementar, construir o "sacar" una o varias issues, seguir con el backlog o "hacer los siguientes slices", aunque no mencione agentes ni revisión.
---

# Implementar issues en megamind

Cada issue de slice (las genera la skill `slice-issues`) se implementa en su propia rama y PR siguiendo la skill `pull-request`. Esta skill añade cómo repartir el trabajo entre agentes, cómo se revisa cada PR y cuándo se mergea.

Tú orquestas y no escribes el código: lees las issues, los docs y el código, preparas el contexto, lanzas a los agentes, vigilas CI y mergeas. Cada papel tiene su modelo:

| Papel | Quién | Modelo |
| --- | --- | --- |
| Orquestar | Tú | El de la sesión |
| Implementar | Un agente por issue, en su worktree | `haiku` |
| Revisar | Un agente nuevo, sin contexto, por PR y por ronda | `sonnet` |

## 1. Leer y ordenar

GraphQL está bloqueado en las sesiones cloud: usa la API REST.

```bash
gh api 'repos/Narfware/megamind/issues?state=open&per_page=100' --jq '.[] | select(.pull_request==null) | "#\(.number)\t\(.title)"'
gh api repos/Narfware/megamind/issues/<n> --jq .body
```

Lee la sección **Dependencias** de cada issue y agrúpalas en oleadas:

- Sin dependencias pendientes → oleada actual, en paralelo.
- «Depende de #N» → espera a que #N esté mergeada en `main`.

No apiles PRs sobre ramas sin mergear: arrastran el diff de la otra y se revisan mal. Antes de empezar, cuéntale al usuario las oleadas en una o dos frases.

## 2. Un agente Haiku por issue, cada uno en su worktree

Lanza un agente por issue de la oleada con `model: "haiku"` e `isolation: "worktree"`, todos en el mismo mensaje para que corran en paralelo. Apunta qué agente (su id) lleva cada issue: lo necesitas para pedirle correcciones con `SendMessage`.

Un modelo pequeño rinde cuando no tiene que adivinar. Tú ya has leído la issue, los docs y el código: el prompt le da ese contexto preparado. Incluye:

- **El cambio:** el cuerpo de la issue copiado entero y tu lectura de qué hay que tocar, con rutas concretas (estrategia, adaptador, tests, registro en `apps/strategies.py`).
- **Las convenciones que aplican**, resumidas y con el doc de donde salen (`CLAUDE.md`, `docs/good-practices.md`, `docs/testing.md`, `docs/architecture.md`, `docs/backtesting.md`). Por ejemplo: TDD; sin `else`/`elif`; imports absolutos; el dominio sin pandas; fechas fijas en los Mothers; la estrategia no mira al futuro. Que lea esos docs y la skill `pull-request` antes de escribir código.
- **Ficheros de referencia:** uno o dos casos parecidos con su ruta, para que copie la forma (por ejemplo `strategies/ichimoku.py` y su test).
- **Paralelo:** qué otras issues se hacen a la vez y sobre qué ficheros, para minimizar conflictos (sobre todo `apps/strategies.py`).
- **Comprobaciones locales:** en el TDD solo los tests que toca (`uv run pytest <ficheros>`). Antes de cada commit, `uv run ruff check` y `uv run ruff format --check`. La suite completa la repite CI al abrir la PR y en cada push (`.github/workflows/ci.yml`).
- **Cierre:** commit y PR contra `main` con `Closes #<n>`, según la skill `pull-request`. **No la mergea.** Tras abrirla, espera a que el job `check` termine y, si falla, lo arregla en la misma rama sin ocultarlo.
- **Respuesta:** URL de la PR, rama, ruta del worktree, SHA del último commit, resultado del job `check` y lo que decidió sin estar en la issue.

Si el agente se atasca con un fallo de CI, pásale tú el log del job (`gh api repos/Narfware/megamind/actions/jobs/<job>/logs`) con `SendMessage`. Lanza la revisión cuando CI esté en verde.

## 3. Revisión por un agente Sonnet nuevo sin contexto

Con CI en verde, lanza **otro agente nuevo** con `model: "sonnet"` (no un fork ni el que implementó). Que no tenga contexto es la idea: revisa lo que hay en la PR, no lo que el autor quería hacer. Su prompt no lleva tu resumen: lee las convenciones de la fuente.

- Revisar la PR `Narfware/megamind#<pr>` contra la issue que cierra: buscar bugs (lógica, casos límite, **mirar al futuro en estrategias o backtest**, datos insuficientes que dan HOLD en silencio, criterios sin cubrir, tests que no prueban lo que dicen) y comprobar `CLAUDE.md` y todos los `docs/`, que lee antes de mirar el diff.
- Hacer checkout de la rama en un worktree propio y leer el diff completo contra `origin/main`. No ejecuta lint ni tests: eso lo hace CI. Mira el resultado del job `check` sobre el SHA que revisa (`gh api repos/Narfware/megamind/commits/<sha>/check-runs`). Con la API, `gh api --paginate repos/Narfware/megamind/pulls/<pr>/files`.
- Publicar el resultado como comentario en la PR, con el cuerpo en un fichero: `gh api repos/Narfware/megamind/issues/<pr>/comments -F body=@<fichero>`.
- Responder con un veredicto claro, **limpia** o la lista de problemas (fichero, línea y por qué), y el SHA que revisó.
- No tocar el código.

## 4. Corregir o mergear

**La revisión encuentra problemas:** pásalos al agente Haiku que implementó (`SendMessage`) para que los corrija en la misma rama. Si alguno le parece un falso positivo, que lo argumente en la PR. Con CI en verde otra vez, nueva revisión con un agente Sonnet nuevo. Tras **tres rondas con problemas**, o si autor y revisor no se ponen de acuerdo, para y pregunta al usuario. Las revisiones repetidas solo por un rebase no cuentan.

**La revisión sale limpia:** mergea tú mismo, sin esperar al usuario, solo si:

1. La rama está al día con `main`. Si no, el agente hace rebase sobre `origin/main`, pasa `uv run ruff` y los tests de los ficheros con conflictos, `git push --force-with-lease` y espera a CI. Un rebase cambia el código que se mergea: va otra revisión con un agente Sonnet nuevo.
2. El último commit es el que se revisó, y el job `check` aparece como `completed success` sobre él. Si no aparece, CI aún no ha arrancado: espera. Si el repo no tiene protección de rama, GitHub mergea aunque CI falle: compruébalo tú.

```bash
gh api repos/Narfware/megamind/pulls/<pr> --jq .head.sha
gh api repos/Narfware/megamind/compare/main...<sha> --jq .behind_by      # 0 = al día con main
gh api repos/Narfware/megamind/commits/<sha>/check-runs --jq '.check_runs[] | "\(.name) \(.status) \(.conclusion)"'
gh api -X PUT repos/Narfware/megamind/pulls/<pr>/merge -f merge_method=merge -f sha=<sha revisado>
```

Con `-f sha=` GitHub rechaza el merge si alguien ha empujado algo tras la revisión. Este es el único caso en que se mergea sin el usuario.

## 5. Siguiente oleada

Cuando todas las PRs de una oleada están mergeadas, borra sus worktrees (`git worktree remove <ruta>`) y pasa a las issues que dependían de ellas, desde el paso 2. Al acabar, resume al usuario cada issue con su PR (enlace completo), si se mergeó y qué encontraron las revisiones.

No escribas ni mergees nada en `main` directamente: todo pasa por rama y PR.
