# Buenas prácticas

Aplican a todo el código de `domain/` y `application/`. Léelo antes de escribir o revisar código.

## Pragmatismo primero: KISS, YAGNI y SOLID

No podemos prever el futuro. Diseñamos para el problema de hoy y añadimos estructura cuando una necesidad real lo pide. Estos principios mandan sobre el resto del documento: si aplicar una regla de abajo complica el código sin una necesidad concreta, no se aplica (y se dice en la PR).

- **KISS:** la solución más simple que resuelve el caso actual y se lee bien. Cada clase, interfaz o capa nueva tiene que pagar su coste con algo que hoy no se puede hacer sin ella.
- **YAGNI:** nada "por si acaso": ni parámetros opcionales sin uso, ni interfaces con una sola implementación sin motivo. Una abstracción aparece con la segunda o tercera necesidad real (regla de tres). Borrar código especulativo es una mejora.
- **SOLID** son herramientas para cuando el código duele al cambiarlo, no una lista a cumplir desde el primer día:

| Principio | Cuándo aplicarlo |
|-----------|------------------|
| **S**ingle Responsibility | Una clase cambia por motivos distintos o mezcla negocio con infraestructura |
| **O**pen/Closed | Ya hay varias variantes reales y cada nueva obliga a tocar la misma cadena de ifs |
| **L**iskov | Siempre que haya herencia; si un subtipo lanza "no soportado", la jerarquía está mal |
| **I**nterface Segregation | Un cliente depende de métodos que no usa |
| **D**ependency Inversion | En los bordes: puertos en `domain/interfaces/`, adaptadores en `infrastructure/`. Dentro del dominio no hace falta una interfaz por clase |

Antes de añadir estructura pregúntate: ¿qué problema **actual** resuelve?, ¿queda más fácil de leer hoy?, y si es por una regla de Object Calisthenics, ¿aporta un concepto de negocio real o solo cumple un número?

## Condicionales: early returns, nunca else

1. **No existe `else` ni `elif`.** Con early return cada condición se resuelve y se olvida.
2. **El if es negativo y sale.** Se comprueba lo que *impide* continuar y se hace `return` o `raise`. El camino feliz queda al final, sin anidar.
3. **Condiciones con nombre.** Si no se lee como una frase de negocio, se extrae a un método privado (`_is_invested()`).
4. **Una guard clause por línea.**

```python
# ✗
if self._cash > 0:
    ...
else:
    raise NothingToInvest()


# ✓
def buy(self, price: float, fee_rate: float) -> None:
    if self.is_invested():
        return
    self._open_position(price, fee_rate)
```

Otras salidas al `else`: polimorfismo cuando un `if` decide comportamiento según un tipo (cada estrategia es una clase), y colecciones vacías / Null Object en lugar de comprobar `None`.

Comprobación: `grep -rnE '\b(else|elif)\b' src/megamind`.

## Object Calisthenics

Fuente: https://developerhandbook.stakater.com/architecture/object-calisthenics.html. Los umbrales numéricos son orientativos y quedan por debajo de KISS y YAGNI. Si incumples uno, justifícalo en la PR.

| # | Regla | En la práctica |
|---|-------|----------------|
| 1 | Un nivel de indentación por método | Si hay anidación, extrae un método |
| 2 | Sin `else` | Early return, polimorfismo, colección vacía |
| 3 | Envolver primitivos | Todo primitivo con reglas es un value object validado en el constructor (`Price`, `Percentage`) cuando aporta; no por defecto |
| 4 | Colecciones de primera clase | `Candles` envuelve las velas y es el sitio de `closes()`, `up_to()`... |
| 5 | Un punto por línea | Pide al objeto que haga algo en vez de hurgar en sus tripas |
| 6 | No abreviar | Nombres claros de 1-2 palabras |
| 7 | Entidades pequeñas | ~50 líneas por clase, máximo 150 |
| 8 | Máximo dos variables de instancia | Agrupa solo si el grupo es un concepto de negocio real (`BacktestConfig`) |
| 9 | Sin getters ni setters | *Tell, don't ask*: `portfolio.buy(...)`, no `portfolio.set_cash(...)`. Los valores entran por el constructor |

Excepciones aceptadas: los DTOs inmutables que cruzan fronteras (`StrategyResult`, `BacktestResult`, `Trade`) exponen sus campos, y las métricas derivadas viven como métodos del propio resultado.

## El test nunca condiciona el dominio

El dominio se diseña por lo que pide el negocio. Si algo cuesta testearlo, se adapta el test (Mother, helper), no el dominio. Nada de métodos, constructores o parámetros por defecto que solo existan para los tests.

## Datos obligatorios

Si un dato es obligatorio, se pasa siempre, también en los Mothers. Nada de valores por defecto ni `x or default` que escondan lo que el objeto necesita. Un parámetro opcional solo existe si el dato es opcional de verdad en el dominio.

## Tipado

Anotaciones de tipo en todo el código público. `dataclass(frozen=True)` para valores. Los enums de dominio son `StrEnum`, y se usa el enum (no su `str`) en los tipos (`operation: Operation`).

## Checklist al escribir o revisar

- [ ] ¿Algún `else`/`elif` o más de un nivel de indentación?
- [ ] ¿Algún primitivo con significado de dominio pasado suelto entre capas?
- [ ] ¿Se devuelve una colección interna mutable?
- [ ] ¿`domain/` o `application/` importan pandas, numpy o infraestructura?
- [ ] ¿La estrategia o el backtester pueden ver velas posteriores a la actual?
- [ ] ¿Hay código que ningún test exige?
