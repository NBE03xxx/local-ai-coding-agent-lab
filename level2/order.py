from models import Order, OrderItem
from repository import ProductRepository
from validators import validate_order


def build_order(
    repository: ProductRepository,
    requested_items: list[tuple[str, int]],
) -> Order:
    items = [
        OrderItem(product=repository.get(sku), quantity=quantity)
        for sku, quantity in requested_items
    ]
    validate_order(items)
    return Order(items=items)
