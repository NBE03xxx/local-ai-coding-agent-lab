from decimal import Decimal

from pricing import calculate_subtotal, calculate_discount, calculate_total


def test_subtotal():
    prices = {
        "A": Decimal("10.00"),
        "B": Decimal("20.00"),
    }

    assert calculate_subtotal(
        [("A", 2), ("B", 1)],
        prices.__getitem__,
    ) == Decimal("40.00")


def test_discount():
    assert calculate_discount(
        Decimal("100.00"),
        Decimal("10"),
        Decimal("10"),
    ) == Decimal("19.00")


def test_total():
    assert calculate_total(
        Decimal("100.00"),
        Decimal("19.00"),
    ) == Decimal("81.00")
