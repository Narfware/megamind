from megamind.domain.position import LongPosition, NoPosition, Position, ShortPosition
from megamind.domain.side import Side


class Portfolio:
    """Caja y posición de un activo, con comisiones.

    Una sola posición a la vez. `open_long` invierte `position_fraction` de la caja
    (1.0 = toda); `open_short` reserva esa misma fracción como garantía a 1x. `close`
    cierra la posición abierta. El resto de la caja queda en efectivo.
    """

    def __init__(
        self,
        cash: float,
        fee_rate: float,
        position_fraction: float,
        funding_rate: float,
    ) -> None:
        self._cash = cash
        self._fee_rate = fee_rate
        self._position_fraction = position_fraction
        self._funding_rate = funding_rate
        self._position: Position = NoPosition()

    def side(self) -> Side | None:
        return self._position.side()

    def is_invested(self) -> bool:
        return self.side() is not None

    def open(self, side: Side, price: float) -> float:
        """Abre una posición del lado dado. Devuelve lo invertido o reservado."""
        if side is Side.LONG:
            return self.open_long(price)
        return self.open_short(price)

    def open_long(self, price: float) -> float:
        """Invierte `position_fraction` de la caja. Devuelve lo invertido."""
        invested = self._cash * self._position_fraction
        if self.is_invested() or invested == 0:
            return 0.0
        self._position = LongPosition(
            units=invested * (1 - self._fee_rate) / price, fee_rate=self._fee_rate
        )
        self._cash -= invested
        return invested

    def open_short(self, price: float) -> float:
        """Reserva `position_fraction` de la caja como garantía. Devuelve esa cifra."""
        margin = self._cash * self._position_fraction
        if self.is_invested() or margin == 0:
            return 0.0
        self._position = ShortPosition(
            units=margin * (1 - self._fee_rate) / price,
            entry_price=price,
            fee_rate=self._fee_rate,
            funding_rate=self._funding_rate,
        )
        self._cash -= margin
        return margin

    def close(self, price: float) -> float:
        """Cierra la posición. Devuelve lo recuperado, neto de comisión."""
        proceeds = self._position.settle(price)
        self._cash += proceeds
        self._position = NoPosition()
        return proceeds

    def charge_funding(self, price: float) -> None:
        """Cobra la financiación de la vela que abre a ese precio, si hay corto."""
        self._position.pay_funding(price)

    def liquidation_price(self) -> float:
        """Precio al que se liquida la posición abierta, o -inf si no se liquida."""
        return self._position.liquidation_price()

    def equity(self, price: float) -> float:
        """Valor total a ese precio, sin comisión de salida."""
        return self._cash + self._position.equity(price)
