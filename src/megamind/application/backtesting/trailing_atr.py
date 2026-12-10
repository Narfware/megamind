from dataclasses import dataclass


@dataclass(frozen=True)
class TrailingAtr:
    """Stop dinámico: sigue al máximo alcanzado, `multiplier` ATR por debajo.

    `period` es el periodo del ATR de Wilder con el que se mide la volatilidad.
    """

    multiplier: float
    period: int

    def __post_init__(self) -> None:
        if self.multiplier <= 0:
            raise ValueError(f"multiplier {self.multiplier} debe ser positivo")
        if self.period <= 0:
            raise ValueError(f"period {self.period} debe ser positivo")
