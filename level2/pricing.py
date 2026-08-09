from decimal import Decimal

from models import OrderItem
from utils import money


def line_subtotal(item: OrderItem) -> Decimal:
    return money(item.product.unit_price * item.quantity)


def merchandise_subtotal(items: list[OrderItem]) -> Decimal:
    total = Decimal("0.00")
    for item in items:
        total += line_subtotal(item)
    return money(total)
