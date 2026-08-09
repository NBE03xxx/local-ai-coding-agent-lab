from decimal import Decimal

from models import Customer
from shipping import shipping_cost


def customer(level):
    return Customer("C1", "Customer", level)


def test_standard_free_shipping_threshold():
    assert shipping_cost(
        Decimal("100.00"),
        customer("standard"),
    ) == Decimal("0.00")


def test_standard_shipping_below_threshold():
    assert shipping_cost(
        Decimal("99.99"),
        customer("standard"),
    ) == Decimal("8.00")


def test_gold_lower_shipping_threshold():
    assert shipping_cost(
        Decimal("75.00"),
        customer("gold"),
    ) == Decimal("0.00")
