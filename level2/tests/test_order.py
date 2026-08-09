from decimal import Decimal

import pytest

from models import Product
from order import build_order
from repository import ProductRepository


@pytest.fixture
def repository():
    return ProductRepository([
        Product("A", "Apple", Decimal("12.00")),
        Product("B", "Book", Decimal("30.00")),
    ])


def test_build_order(repository):
    order = build_order(repository, [("A", 2), ("B", 1)])
    assert len(order.items) == 2
    assert order.items[0].product.sku == "A"


def test_unknown_product_is_rejected(repository):
    with pytest.raises(ValueError):
        build_order(repository, [("Z", 1)])


def test_empty_order_is_rejected(repository):
    with pytest.raises(ValueError):
        build_order(repository, [])
