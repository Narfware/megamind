from dataclasses import dataclass

from megamind.application.backtesting.trailing_atr import TrailingAtr


@dataclass(frozen=True)
class BacktestConfig:
    initial_cash: float
    fee_rate: float
    stop_loss_rate: float | None  # None: sin stop loss
    position_fraction: float  # Parte de la caja que se invierte en cada compra
    trailing_atr: TrailingAtr | None  # None: sin stop dinámico
    allow_short: bool  # Con False, SELL solo cierra largos (comportamiento original)
    funding_rate: float  # Financiación por vela con un corto abierto, sobre su valor

    def __post_init__(self) -> None:
        if self.funding_rate < 0:
            raise ValueError(f"funding_rate {self.funding_rate} no puede ser negativa")
        if self.stop_loss_rate is not None and not 0 < self.stop_loss_rate < 1:
            raise ValueError(
                f"stop_loss_rate {self.stop_loss_rate} debe estar en (0, 1)"
            )
        if not 0 < self.position_fraction <= 1:
            raise ValueError(
                f"position_fraction {self.position_fraction} debe estar en (0, 1]"
            )
        if self.stop_loss_rate is not None and self.trailing_atr is not None:
            raise ValueError("stop_loss_rate y trailing_atr son excluyentes")
