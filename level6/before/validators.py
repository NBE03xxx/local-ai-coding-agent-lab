def validate_rate(rate):
    if rate < 0 or rate > 100:
        raise ValueError("invalid rate")


def validate_quantity(quantity):
    if quantity <= 0:
        raise ValueError("invalid quantity")


def validate_order_items(items):
    if not items:
        raise ValueError("empty order")

    for product_id, quantity in items:
        if not product_id:
            raise ValueError("invalid product id")
        validate_quantity(quantity)
