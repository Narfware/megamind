import math
from datetime import datetime

import pytest

from megamind.domain.candle import Candle
from megamind.domain.side import Side
from megamind.domain.stop_rules import stop_rules_for

TIME = datetime(2024, 1, 1)


def candle(open_: float, high: float, low: float, close: float) -> Candle:
    return Candle(
        timestamp=TIME, open=open_, high=high, low=low, close=close, volume=1000
    )


class TestLongStopRules:
    def test_a_fixed_stop_sits_below_the_entry(self) -> None:
        # Entrada 100 con un 5 %: el stop queda en 95
        assert stop_rules_for(Side.LONG).fixed_level(100, 0.05) == pytest.approx(95)

    def test_a_trailing_stop_sits_below_the_peak(self) -> None:
        # Máximo 120 y 6 de distancia: el stop queda en 114
        assert stop_rules_for(Side.LONG).trailing_level(120, 6) == pytest.approx(114)

    def test_a_higher_level_is_tighter_for_a_long(self) -> None:
        rules = stop_rules_for(Side.LONG)

        assert rules.is_tighter(114, 110)
        assert not rules.is_tighter(114, 120)

    def test_the_low_touching_the_level_hits_a_long_stop(self) -> None:
        rules = stop_rules_for(Side.LONG)

        assert rules.is_hit(candle(100, 102, 94, 98), 95)
        assert not rules.is_hit(candle(100, 102, 96, 98), 95)

    def test_a_long_exits_at_the_level_or_at_the_open_after_a_gap(self) -> None:
        rules = stop_rules_for(Side.LONG)

        assert rules.exit_price(candle(100, 101, 90, 92), 95) == 95
        assert rules.exit_price(candle(90, 91, 88, 89), 95) == 90

    def test_the_best_extreme_of_a_long_is_its_highest_high(self) -> None:
        rules = stop_rules_for(Side.LONG)

        assert rules.best_extreme(120, candle(118, 125, 117, 119)) == 125
        assert rules.best_extreme(120, candle(118, 119, 117, 118)) == 120

    def test_a_long_without_stop_never_hits(self) -> None:
        assert stop_rules_for(Side.LONG).unset_level == -math.inf


class TestShortStopRules:
    def test_a_fixed_stop_sits_above_the_entry(self) -> None:
        # Entrada 100 con un 5 %: el stop queda en 105
        assert stop_rules_for(Side.SHORT).fixed_level(100, 0.05) == pytest.approx(105)

    def test_a_trailing_stop_sits_above_the_trough(self) -> None:
        # Mínimo 80 y 6 de distancia: el stop queda en 86
        assert stop_rules_for(Side.SHORT).trailing_level(80, 6) == pytest.approx(86)

    def test_a_lower_level_is_tighter_for_a_short(self) -> None:
        rules = stop_rules_for(Side.SHORT)

        assert rules.is_tighter(86, 90)
        assert not rules.is_tighter(86, 80)

    def test_the_high_touching_the_level_hits_a_short_stop(self) -> None:
        rules = stop_rules_for(Side.SHORT)

        assert rules.is_hit(candle(100, 106, 99, 101), 105)
        assert not rules.is_hit(candle(100, 104, 99, 101), 105)

    def test_a_short_exits_at_the_level_or_at_the_open_after_a_gap(self) -> None:
        rules = stop_rules_for(Side.SHORT)

        assert rules.exit_price(candle(100, 110, 99, 108), 105) == 105
        assert rules.exit_price(candle(108, 112, 107, 110), 105) == 108

    def test_the_best_extreme_of_a_short_is_its_lowest_low(self) -> None:
        rules = stop_rules_for(Side.SHORT)

        assert rules.best_extreme(80, candle(82, 83, 75, 78)) == 75
        assert rules.best_extreme(80, candle(82, 85, 81, 84)) == 80

    def test_a_short_without_stop_never_hits(self) -> None:
        assert stop_rules_for(Side.SHORT).unset_level == math.inf
