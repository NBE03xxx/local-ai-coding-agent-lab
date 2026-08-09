from decimal import Decimal

from models import Product
from repository import ProductRepository
from pricing import calculate_total


def test_total():
    repo = ProductRepository([
        Product("A", "A", Decimal("10.00")),
        Product("B", "B", Decimal("20.00")),
    ])

    assert calculate_total(repo, [("A", 2), ("B", 1)]) == Decimal("40.00")
