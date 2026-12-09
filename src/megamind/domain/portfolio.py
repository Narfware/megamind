class Portfolio:
    """Caja y posición de un activo, todo dentro o todo fuera, con comisiones."""

    def __init__(self, cash: float, fee_rate: float) -> None:
        self._cash = cash
        self._units = 0.0
        self._fee_rate = fee_rate

    def is_invested(self) -> bool:
        return self._units > 0

    def buy(self, price: float) -> None:
        if self.is_invested():
            return
        self._units = self._cash * (1 - self._fee_rate) / price
        self._cash = 0.0

    def sell(self, price: float) -> None:
        if not self.is_invested():
            return
        self._cash = self._units * price * (1 - self._fee_rate)
        self._units = 0.0

    def equity(self, price: float) -> float:
        """Valor total a ese precio, sin comisión de salida."""
        return self._cash + self._units * price
