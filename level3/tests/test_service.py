from datetime import date
from decimal import Decimal

import pytest

from models import Coupon, Customer, Product
from repository import Repository
from service import calculate_order


@pytest.fixture
def repository():
    return Repository(
        products=[
            Product("A", "Apple", Decimal("25.00")),
            Product("B", "Book", Decimal("40.00")),
            Product("C", "Chair", Decimal("60.00")),
        ],
        customers=[
            Customer("standard", "Standard", "standard"),
            Customer("silver", "Silver", "silver"),
            Customer("gold", "Gold", "gold"),
        ],
        coupons=[
            Coupon(
                "SAVE10",
                Decimal("10"),
                date(2030, 12, 31),
            ),
        ],
    )


def test_basic_order(repository):
    result = calculate_order(
        repository,
        "standard",
        [("A", 2), ("B", 1)],
        Decimal("0"),
        Decimal("10"),
    )

    assert result["subtotal"] == Decimal("90.00")
    assert result["discounted_total"] == Decimal("90.00")
    assert result["tax"] == Decimal("9.00")
    assert result["shipping"] == Decimal("8.00")
    assert result["total"] == Decimal("107.00")


def test_gold_member_discount(repository):
    result = calculate_order(
        repository,
        "gold",
        [("C", 2)],
        Decimal("0"),
        Decimal("10"),
    )

    assert result["subtotal"] == Decimal("120.00")
    assert result["membership_discount"] == Decimal("6.00")
    assert result["discounted_total"] == Decimal("114.00")
    assert result["shipping"] == Decimal("0.00")


def test_coupon_order(repository):
    result = calculate_order(
        repository,
        "standard",
        [("C", 2)],
        Decimal("0"),
        Decimal("10"),
        coupon_code="save10",
        today=date(2029, 1, 1),
    )

    assert result["subtotal"] == Decimal("120.00")
    assert result["coupon_discount"] == Decimal("12.00")
    assert result["discounted_total"] == Decimal("108.00")
    assert result["tax"] == Decimal("10.80")
    assert result["shipping"] == Decimal("0.00")
    assert result["total"] == Decimal("118.80")


def test_discount_and_membership(repository):
    result = calculate_order(
        repository,
        "silver",
        [("B", 2)],
        Decimal("10"),
        Decimal("10"),
    )

    assert result["subtotal"] == Decimal("80.00")
    assert result["ordinary_discount"] == Decimal("8.00")
    assert result["membership_discount"] == Decimal("1.44")
    assert result["discounted_total"] == Decimal("70.56")
    assert result["shipping"] == Decimal("8.00")
    assert result["total"] == Decimal("85.62")


def test_invalid_customer(repository):
    with pytest.raises(ValueError):
        calculate_order(
            repository,
            "missing",
            [("A", 1)],
            Decimal("0"),
            Decimal("10"),
        )


def test_invalid_quantity(repository):
    with pytest.raises(ValueError):
        calculate_order(
            repository,
            "standard",
            [("A", 0)],
            Decimal("0"),
            Decimal("10"),
        )


def test_shipping_uses_discounted_amount_standard(repository):
    repo = Repository(
        products=[Product("X", "Widget", Decimal("50.00"))],
        customers=[Customer("standard", "Standard", "standard")],
        coupons=[],
    )

    result = calculate_order(
        repo,
        "standard",
        [("X", 2)],
        Decimal("20"),
        Decimal("10"),
    )

    assert result["subtotal"] == Decimal("100.00")
    assert result["discounted_total"] == Decimal("80.00")
    assert result["shipping"] == Decimal("8.00")


def test_shipping_uses_discounted_amount_gold(repository):
    repo = Repository(
        products=[Product("X", "Widget", Decimal("50.00"))],
        customers=[Customer("gold", "Gold", "gold")],
        coupons=[
            Coupon("SAVE80", Decimal("80"), date(2030, 12, 31)),
        ],
    )

    result = calculate_order(
        repo,
        "gold",
        [("X", 2)],
        Decimal("0"),
        Decimal("10"),
        coupon_code="SAVE80",
        today=date(2029, 1, 1),
    )

    assert result["subtotal"] == Decimal("100.00")
    assert result["discounted_total"] == Decimal("19.00")
    assert result["shipping"] == Decimal("8.00")


def test_invalid_tax(repository):
    with pytest.raises(ValueError):
        calculate_order(
            repository,
            "standard",
            [("A", 1)],
            Decimal("0"),
            Decimal("101"),
        )
