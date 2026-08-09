from decimal import Decimal

from shipping import shipping_cost


def test_shipping_below_threshold():
    assert shipping_cost(Decimal("99.99")) == Decimal("8.00")


def test_shipping_at_threshold():
    assert shipping_cost(Decimal("100.00")) == Decimal("0.00")


def test_shipping_above_threshold():
    assert shipping_cost(Decimal("120.00")) == Decimal("0.00")
