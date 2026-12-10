import pytest

from megamind.domain.portfolio import Portfolio


class TestPortfolioLong:
    def test_buys_the_position_fraction_of_the_cash_and_keeps_the_fee_in_the_units(
        self,
    ) -> None:
        portfolio = Portfolio(
            cash=1000, fee_rate=0.01, position_fraction=0.5, funding_rate=0.0
        )

        invested = portfolio.open_long(price=100)

        # Invierte 500; 500 * 0.99 / 100 = 4,95 unidades. Quedan 500 en caja
        assert invested == 500
        assert portfolio.is_invested()
        assert portfolio.equity(price=100) == pytest.approx(500 + 4.95 * 100)

    def test_sells_the_whole_position_net_of_the_exit_fee(self) -> None:
        portfolio = Portfolio(
            cash=1000, fee_rate=0.01, position_fraction=0.5, funding_rate=0.0
        )
        portfolio.open_long(price=100)

        proceeds = portfolio.close(price=120)

        # 4,95 * 120 * 0.99 = 588,06. Caja: 500 + 588,06
        assert proceeds == pytest.approx(588.06)
        assert not portfolio.is_invested()
        assert portfolio.equity(price=120) == pytest.approx(1088.06)

    def test_ignores_a_buy_while_invested(self) -> None:
        portfolio = Portfolio(
            cash=1000, fee_rate=0, position_fraction=1, funding_rate=0.0
        )
        portfolio.open_long(price=100)

        invested_again = portfolio.open_long(price=50)

        # No compra otra vez: la caja sigue vacía y las unidades son las de la primera
        assert invested_again == 0
        assert portfolio.equity(price=100) == pytest.approx(1000)

    def test_ignores_a_close_while_flat(self) -> None:
        portfolio = Portfolio(
            cash=1000, fee_rate=0, position_fraction=1, funding_rate=0.0
        )

        proceeds = portfolio.close(price=100)

        assert proceeds == 0
        assert portfolio.equity(price=100) == 1000


class TestPortfolioShort:
    def test_a_short_gains_when_the_price_falls(self) -> None:
        portfolio = Portfolio(
            cash=1000, fee_rate=0, position_fraction=1, funding_rate=0.0
        )
        portfolio.open_short(price=100)

        # 10 unidades vendidas a 100. A 90 valen 10 * (100 - 90) = 100 de ganancia
        assert portfolio.equity(price=90) == pytest.approx(1100)
        assert portfolio.close(price=90) == pytest.approx(1100)

    def test_a_short_loses_when_the_price_rises(self) -> None:
        portfolio = Portfolio(
            cash=1000, fee_rate=0, position_fraction=1, funding_rate=0.0
        )
        portfolio.open_short(price=100)

        # A 110 pierde 10 * 10 = 100 sobre la garantía
        assert portfolio.close(price=110) == pytest.approx(900)

    def test_a_round_trip_at_the_same_price_pays_one_fee_per_side(self) -> None:
        portfolio = Portfolio(
            cash=1000, fee_rate=0.01, position_fraction=1, funding_rate=0.0
        )
        portfolio.open_short(price=100)

        # Garantía neta 990 (la comisión de entrada sale de ella) y 9,9 unidades.
        # Al cerrar a 100 paga 9,9 * 100 * 0.01 = 9,9 de comisión de salida: 980,10.
        # Es lo mismo que un largo redondo (1000 -> 980,10)
        assert portfolio.close(price=100) == pytest.approx(980.1)

    def test_the_fees_come_out_of_the_short_result_on_each_side(self) -> None:
        portfolio = Portfolio(
            cash=1000, fee_rate=0.01, position_fraction=1, funding_rate=0.0
        )
        portfolio.open_short(price=100)

        # 9,9 unidades: gana 9,9 * (100 - 90) = 99. Comisión de salida 9,9 * 90 * 0.01
        # = 8,91. Caja: 990 + 99 - 8,91 = 1080,09
        assert portfolio.close(price=90) == pytest.approx(1080.09)

    def test_a_short_only_reserves_the_position_fraction_of_the_cash(self) -> None:
        portfolio = Portfolio(
            cash=1000, fee_rate=0, position_fraction=0.5, funding_rate=0.0
        )

        garantia = portfolio.open_short(price=100)

        # Garantía 500 (5 unidades a 100). Los otros 500 siguen en caja
        assert garantia == 500
        assert portfolio.equity(price=100) == pytest.approx(1000)
        assert portfolio.close(price=90) == pytest.approx(550)

    def test_a_short_is_not_opened_while_invested(self) -> None:
        portfolio = Portfolio(
            cash=1000, fee_rate=0, position_fraction=1, funding_rate=0.0
        )
        portfolio.open_long(price=100)

        garantia = portfolio.open_short(price=100)

        assert garantia == 0
        assert portfolio.is_invested()


class TestPortfolioFunding:
    def test_funding_reduces_the_short_margin_by_rate_times_units_times_price(
        self,
    ) -> None:
        portfolio = Portfolio(
            cash=1000, fee_rate=0, position_fraction=1, funding_rate=0.01
        )
        portfolio.open_short(price=100)

        # 10 unidades: 0,01 * 10 * 100 = 10 sale de la garantía (no hay caja libre)
        portfolio.charge_funding(price=100)

        assert portfolio.equity(price=100) == pytest.approx(990)
        assert portfolio.close(price=100) == pytest.approx(990)

    def test_a_long_pays_no_funding(self) -> None:
        portfolio = Portfolio(
            cash=1000, fee_rate=0, position_fraction=1, funding_rate=0.01
        )
        portfolio.open_long(price=100)

        portfolio.charge_funding(price=100)

        assert portfolio.equity(price=100) == pytest.approx(1000)
