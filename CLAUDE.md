# megamind

Bot de trading en Python con el objetivo de **probar distintas estrategias y validarlas con backtesting** antes de operar con dinero. Código en `src/megamind`, tests en `src/tests` (espejo de `src/megamind`). Lint y formato con ruff (`ruff check`, `ruff format`), tests con pytest. Imports siempre absolutos (`from megamind...`), nunca relativos.

## Reglas que aplican siempre

- **Nunca push directo a `main`.** Todo cambio va en rama propia con PR contra `main` → skill `pull-request`.
- **Implementar issues** (paralelizar con agentes y worktrees, revisión de cada PR por un agente sin contexto, merge si sale limpia) → skill `implement-issues`.
- **Planificar** (bajar una idea a issues pequeñas) → skill `slice-issues`.
- **Buenas prácticas** (KISS, YAGNI, SOLID, prohibido `else`, early returns, Object Calisthenics) → `docs/good-practices.md`
- **Testing** (TDD, unitarios de estrategias y casos de uso, Object Mothers) → `docs/testing.md`
- **Arquitectura** (capas, fronteras y cómo añadir una estrategia o un broker) → `docs/architecture.md`
- **Backtesting** (supuestos para que un resultado no mienta) → `docs/backtesting.md`

Antes de dar algo por hecho: `ruff check && ruff format --check && pytest`.
