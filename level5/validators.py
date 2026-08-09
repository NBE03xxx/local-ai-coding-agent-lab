def validate_items(items):
    if not items:
        raise ValueError("order must contain items")

    for product_id, quantity in items:
        if not product_id:
            raise ValueError("product_id is required")
        if quantity <= 0:
            raise ValueError("quantity must be positive")
