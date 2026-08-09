def validate_items(items):
    if not items:
        raise ValueError("items required")

    for product_id, quantity in items:
        if not product_id:
            raise ValueError("product_id required")

        if quantity <= 0:
            raise ValueError("quantity must be positive")
