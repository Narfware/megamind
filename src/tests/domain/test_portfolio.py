import pytest

from megamind.domain.portfolio import Portfolio


class TestPortfolioLong:
    def test_buys_the_position_fraction_of_the_cash_and_keeps_the_fee_in_the_units(
        self,
    ) -> None:
        portfolio = Portfolio(cash=1000, fee_rate=0.01, position_fraction=0.5)

        invested = portfolio.buy(price=100)

        # Invierte 500; 500 * 0.99 / 100 = 4,95 unidades. Quedan 500 en caja
        assert invested == 500
        assert portfolio.is_invested()
        assert portfolio.equity(price=100) == pytest.approx(500 + 4.95 * 100)

    def test_sells_the_whole_position_net_of_the_exit_fee(self) -> None:
        portfolio = Portfolio(cash=1000, fee_rate=0.01, position_fraction=0.5)
        portfolio.buy(price=100)

        proceeds = portfolio.sell(price=120)

        # 4,95 * 120 * 0.99 = 588,06. Caja: 500 + 588,06
        assert proceeds == pytest.approx(588.06)
        assert not portfolio.is_invested()
        assert portfolio.equity(price=120) == pytest.approx(1088.06)

    def test_ignores_a_buy_while_invested(self) -> None:
        portfolio = Portfolio(cash=1000, fee_rate=0, position_fraction=1)
        portfolio.buy(price=100)

        invested_again = portfolio.buy(price=50)

        # No compra otra vez: la caja sigue vacía y las unidades son las de la primera
        assert invested_again == 0
        assert portfolio.equity(price=100) == pytest.approx(1000)

    def test_ignores_a_sell_while_flat(self) -> None:
        portfolio = Portfolio(cash=1000, fee_rate=0, position_fraction=1)

        proceeds = portfolio.sell(price=100)

        assert proceeds == 0
        assert portfolio.equity(price=100) == 1000
