from decimal import Decimal
from money import money


def calculate_total(products, items):
    total = Decimal("0.00")

    for product_id, quantity in items:
        product = products.get(product_id)
        if quantity <= 0:
            raise ValueError("quantity must be positive")

        total += product.price * Decimal(quantity)

    return money(total)
