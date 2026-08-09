from decimal import Decimal

import pytest

from discount import discount_amount, discounted_amount


def test_discount_amount():
    assert discount_amount(
        Decimal("100.00"), Decimal("10")
    ) == Decimal("10.00")


def test_discounted_amount():
    assert discounted_amount(
        Decimal("100.00"), Decimal("10")
    ) == Decimal("90.00")


def test_zero_discount():
    assert discounted_amount(
        Decimal("55.55"), Decimal("0")
    ) == Decimal("55.55")


def test_invalid_discount():
    with pytest.raises(ValueError):
        discounted_amount(Decimal("100"), Decimal("101"))
