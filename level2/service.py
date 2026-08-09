from decimal import Decimal

from discount import discounted_amount
from order import build_order
from pricing import merchandise_subtotal
from repository import ProductRepository
from shipping import shipping_cost
from utils import money


def calculate_order(
    repository: ProductRepository,
    requested_items: list[tuple[str, int]],
    discount_rate: Decimal,
    tax_rate: Decimal,
) -> dict:
    order = build_order(repository, requested_items)
    subtotal = merchandise_subtotal(order.items)
    discounted_total = discounted_amount(subtotal, discount_rate)
    tax = money(discounted_total * tax_rate / Decimal("100"))
    shipping = shipping_cost(discounted_total)
    total = money(discounted_total + tax + shipping)

    return {
        "subtotal": subtotal,
        "discount": money(subtotal - discounted_total),
        "discounted_total": discounted_total,
        "tax": tax,
        "shipping": shipping,
        "total": total,
    }
