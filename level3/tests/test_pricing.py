from decimal import Decimal

from models import OrderItem, Product
from pricing import line_subtotal, merchandise_subtotal


def item(price, quantity, sku="P"):
    return OrderItem(
        Product(sku, "Product", Decimal(price)),
        quantity,
    )


def test_line_subtotal():
    assert line_subtotal(item("12.34", 3)) == Decimal("37.02")


def test_merchandise_subtotal():
    assert merchandise_subtotal(
        [item("10.00", 2), item("3.50", 4)]
    ) == Decimal("34.00")


def test_line_rounding():
    assert line_subtotal(item("10.005", 1)) == Decimal("10.01")
