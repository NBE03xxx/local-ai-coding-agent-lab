from decimal import Decimal

from models import Customer
from discounts import (
    apply_discount,
    membership_discount,
    percentage_discount,
)


def customer(level):
    return Customer("C1", "Customer", level)


def test_percentage_discount():
    assert percentage_discount(
        Decimal("100.00"),
        Decimal("10"),
    ) == Decimal("10.00")


def test_silver_membership_discount():
    assert membership_discount(
        Decimal("100.00"),
        customer("silver"),
    ) == Decimal("2.00")


def test_gold_membership_discount():
    assert membership_discount(
        Decimal("100.00"),
        customer("gold"),
    ) == Decimal("5.00")


def test_discount_never_goes_negative():
    assert apply_discount(
        Decimal("10.00"),
        Decimal("15.00"),
    ) == Decimal("0.00")
