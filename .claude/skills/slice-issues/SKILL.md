---
name: slice-issues
description: Baja una idea o un objetivo de megamind (una estrategia, una fuente de datos, una mejora del backtester, el broker) a issues de GitHub, una por slice, con la plantilla del proyecto. Úsala cuando el usuario pida planificar, trocear, "bajar a issues", preparar el backlog o decidir qué se construye después, aunque no diga "slice".
---

# Bajar una idea a issues por slices

Un **slice** es el trozo más pequeño que deja al usuario hacer algo nuevo con el bot, de punta a punta: "probar la estrategia X en backtesting y ver sus métricas", "cargar velas desde un CSV". No se trocea por capas: "el puerto del broker" no es un slice, "operar en simulado con precios reales" sí.

## Fuentes

Lee antes de proponer nada, con la API REST (GraphQL está bloqueado en las sesiones cloud):

```bash
gh api 'repos/Narfware/megamind/issues?state=all&per_page=100' --jq '.[] | "\(.number)\t\(.state)\t\(if .pull_request then "PR" else "issue" end)\t\(.title)"'
```

Mira también `docs/architecture.md` (qué existe y qué queda pendiente), `src/megamind` y las PRs mergeadas para no planificar lo hecho ni contradecirlo.

## Cómo trocear

1. **Empieza por lo que permite aprender antes**: más estrategias comparables y backtests fiables van antes que operar en real.
2. **Tiene que poder enseñarse.** Al cerrarlo, el usuario lanza un comando y ve algo que antes no podía. Si no, es una capa: júntalo con lo que lo usa.
3. **Pequeño.** Una PR que se revisa de una sentada. Más de una estrategia nueva, o una estrategia más un adaptador nuevo más un cambio del backtester, se parte.
4. **Sin trabajo especulativo** (KISS y YAGNI de `docs/good-practices.md`): ni puertos sin consumidor ni campos para fases futuras. La infraestructura entra en el primer slice que la necesita.
5. **Ordena por dependencias.** Cada slice dice de cuál depende; evita cadenas largas.

## Proceso

1. Lee las fuentes y el estado del código.
2. Propón la lista en el chat **antes de crear nada**: tabla con orden, título, dependencias y una línea de por qué ese orden. Señala las decisiones que solo puede tomar el usuario (mercado, marco temporal, comisiones, parámetros).
3. Con el visto bueno, crea las issues **en orden de dependencia**, para citar el número real de las anteriores. Usa [slice-template.md](slice-template.md) y escribe el cuerpo en un fichero del scratchpad:

   ```bash
   gh api repos/Narfware/megamind/issues -f title="<título>" -F body=@<fichero> --jq .html_url
   ```

4. Pasa al usuario los enlaces y lo que quedó sin decidir.

Crear issues es visible para todo el repo: no lo hagas sin el visto bueno del paso 2. Si el usuario solo pide la propuesta, para en el paso 2.

## Reglas de redacción

- En español, frases cortas. El título, en infinitivo y con lo que gana el usuario: "Probar el cruce de medias en backtesting", no "Implementar SmaCrossStrategy".
- Los criterios de aceptación son comportamiento observable, verificable con un test o ejecutando el CLI.
- No diseñes la implementación (clases, ficheros): eso se decide al hacer la PR, siguiendo `docs/`.
- Lo que no se hace va en *Fuera de alcance*.
- Si una decisión depende del usuario, ponla en *Preguntas abiertas* en vez de suponerla.
