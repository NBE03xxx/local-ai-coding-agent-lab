from decimal import Decimal

from models import OrderItem, Product


def validate_product(product: Product) -> None:
    if not product.sku:
        raise ValueError("product sku must not be empty")
    if not product.name:
        raise ValueError("product name must not be empty")
    if product.unit_price < Decimal("0"):
        raise ValueError("product price must be non-negative")


def validate_order_item(item: OrderItem) -> None:
    validate_product(item.product)
    if item.quantity <= 0:
        raise ValueError("quantity must be positive")


def validate_order(items: list[OrderItem]) -> None:
    if not items:
        raise ValueError("order must contain at least one item")
    for item in items:
        validate_order_item(item)
