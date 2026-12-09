import ast
from pathlib import Path

PACKAGE = Path(__file__).parents[1] / "megamind"

# Qué paquetes de megamind no puede importar cada capa (ver docs/architecture.md)
FORBIDDEN = {
    "domain": ("application", "infrastructure", "apps"),
    "application": ("infrastructure", "apps"),
    "infrastructure": ("apps",),
}


def imported_modules(path: Path) -> list[str]:
    modules: list[str] = []
    for node in ast.walk(ast.parse(path.read_text())):
        if isinstance(node, ast.Import):
            modules += [alias.name for alias in node.names]
        if isinstance(node, ast.ImportFrom) and node.module:
            modules.append(node.module)
    return modules


def test_layers_only_depend_on_the_layers_below() -> None:
    violations = [
        f"{path.relative_to(PACKAGE)} importa {module}"
        for layer, forbidden in FORBIDDEN.items()
        for path in (PACKAGE / layer).rglob("*.py")
        for module in imported_modules(path)
        if module.split(".")[:2] in [["megamind", name] for name in forbidden]
    ]

    assert violations == []
