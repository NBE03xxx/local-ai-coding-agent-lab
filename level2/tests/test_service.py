from decimal import Decimal

import pytest

from models import Product
from repository import ProductRepository
from service import calculate_order


@pytest.fixture
def repository():
    return ProductRepository([
        Product("A", "Apple", Decimal("25.00")),
        Product("B", "Book", Decimal("40.00")),
        Product("C", "Chair", Decimal("60.00")),
    ])


def test_basic_order(repository):
    result = calculate_order(
        repository,
        [("A", 2), ("B", 1)],
        Decimal("0"),
        Decimal("10"),
    )
    assert result["subtotal"] == Decimal("90.00")
    assert result["discounted_total"] == Decimal("90.00")
    assert result["tax"] == Decimal("9.00")
    assert result["shipping"] == Decimal("8.00")
    assert result["total"] == Decimal("107.00")


def test_discounted_order(repository):
    result = calculate_order(
        repository,
        [("C", 2)],
        Decimal("10"),
        Decimal("10"),
    )
    assert result["subtotal"] == Decimal("120.00")
    assert result["discount"] == Decimal("12.00")
    assert result["discounted_total"] == Decimal("108.00")
    assert result["tax"] == Decimal("10.80")
    assert result["shipping"] == Decimal("0.00")
    assert result["total"] == Decimal("118.80")


def test_multiple_items(repository):
    result = calculate_order(
        repository,
        [("A", 1), ("B", 1)],
        Decimal("10"),
        Decimal("8"),
    )
    assert result["subtotal"] == Decimal("65.00")
    assert result["discounted_total"] == Decimal("58.50")
    assert result["shipping"] == Decimal("8.00")
    assert result["total"] == Decimal("71.18")


def test_invalid_quantity(repository):
    with pytest.raises(ValueError):
        calculate_order(
            repository,
            [("A", 0)],
            Decimal("0"),
            Decimal("10"),
        )


def test_shipping_uses_discounted_amount():
    """Shipping threshold must be evaluated against discounted merchandise amount."""
    repo = ProductRepository([
        Product("X", "Item", Decimal("120.00")),
    ])
    result = calculate_order(
        repo,
        [("X", 1)],
        Decimal("20"),
        Decimal("10"),
    )
    assert result["subtotal"] == Decimal("120.00")
    assert result["discounted_total"] == Decimal("96.00")
    assert result["shipping"] == Decimal("8.00")
    assert result["tax"] == Decimal("9.60")
    assert result["total"] == Decimal("113.60")


def test_invalid_discount(repository):
    with pytest.raises(ValueError):
        calculate_order(
            repository,
            [("A", 1)],
            Decimal("101"),
            Decimal("10"),
        )
