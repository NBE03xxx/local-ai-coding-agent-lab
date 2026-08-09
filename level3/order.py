from models import OrderItem
from repository import Repository
from validators import validate_order_item


def build_items(
    repository: Repository,
    requested_items: list[tuple[str, int]],
) -> list[OrderItem]:
    if not requested_items:
        raise ValueError("order must contain at least one item")

    items = []

    for sku, quantity in requested_items:
        item = OrderItem(
            product=repository.product(sku),
            quantity=quantity,
        )
        validate_order_item(item)
        items.append(item)

    return items
