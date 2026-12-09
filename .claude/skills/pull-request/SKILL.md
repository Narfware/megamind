---
name: pull-request
description: Flujo para subir cambios en megamind - rama propia, commit y PR contra main para revisión. Úsala siempre que vayas a hacer commit, push, abrir o actualizar una PR, o cuando el usuario diga "sube esto", "mergea", "guárdalo en el repo" o similar, aunque no mencione PRs.
---

# Subir cambios en megamind

El usuario revisa todo antes de que llegue a `main`, así que nada se sube directamente ahí: un push a `main` se salta esa revisión y no se puede deshacer limpiamente. Si la sesión te asigna una rama de trabajo concreta, trabaja y empuja en esa rama y no en otra.

## Pasos

1. Parte de `main` actualizado: `git fetch origin main && git checkout -b <tipo>/<descripcion-corta> origin/main`.
   - Tipos: `feat/`, `fix/`, `refactor/`, `docs/`, `test/`, `chore/`.
2. Antes de hacer commit: `uv run ruff check`, `uv run ruff format --check` y `uv run pytest` (la suite es pequeña y rápida). CI (`.github/workflows/ci.yml`) lo repite en cada PR. Si CI falla, arréglalo o explícalo en la PR; no lo ocultes.
3. Commits pequeños con mensaje en imperativo que explique el porqué.
4. Push: `git push -u origin <rama>`.
5. Abre la PR contra `main` con la API REST (en las sesiones cloud GraphQL está bloqueado, así que `gh pr create` falla):

   ```bash
   gh api repos/Narfware/megamind/pulls -f base=main -f head=<rama> \
     -f title="<título>" -f body="<cuerpo>" --jq .html_url
   ```

6. Cuerpo de la PR: `## Resumen` con lo que cambia y por qué, y `## Cómo probarlo` si aplica (para estrategias, el comando de backtest). Si incumples una regla de `docs/good-practices.md`, dilo aquí.
7. Pasa el enlace al usuario. No la mergees tú: el merge lo decide el usuario. Única excepción: las PRs de issues hechas con la skill `implement-issues`, que se mergean cuando la revisión de un agente sin contexto sale limpia y CI está en verde.

Si la rama de una PR abierta todavía no está mergeada y el cambio nuevo es parte del mismo tema, añade commits a esa rama en lugar de abrir otra PR.
