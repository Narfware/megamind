class Portfolio:
    """Caja y posición de un activo, con comisiones.

    Una sola posición a la vez. `buy` invierte `position_fraction` de la caja
    (1.0 = toda); el resto se queda en caja. `sell` vende toda la posición.
    """

    def __init__(self, cash: float, fee_rate: float, position_fraction: float) -> None:
        self._cash = cash
        self._units = 0.0
        self._fee_rate = fee_rate
        self._position_fraction = position_fraction

    def is_invested(self) -> bool:
        return self._units > 0

    def buy(self, price: float) -> float:
        """Invierte `position_fraction` de la caja. Devuelve lo invertido."""
        if self.is_invested():
            return 0.0
        invested = self._cash * self._position_fraction
        self._units = invested * (1 - self._fee_rate) / price
        self._cash -= invested
        return invested

    def sell(self, price: float) -> float:
        """Vende toda la posición. Devuelve lo cobrado, neto de comisión."""
        if not self.is_invested():
            return 0.0
        proceeds = self._units * price * (1 - self._fee_rate)
        self._cash += proceeds
        self._units = 0.0
        return proceeds

    def equity(self, price: float) -> float:
        """Valor total a ese precio, sin comisión de salida."""
        return self._cash + self._units * price
