def calculate_total(price, quantity, tax_rate):
    if price < 0:
        raise ValueError("price must be non-negative")
    if quantity < 0:
        raise ValueError("quantity must be non-negative")
    if not (0 <= tax_rate <= 1):
        raise ValueError("tax_rate must be between 0 and 1")

    subtotal = price * quantity
    tax = round(subtotal * tax_rate, 2)
    return round(subtotal + tax, 2)


def calculate_multiple(items, tax_rate):
    if not (0 <= tax_rate <= 1):
        raise ValueError("tax_rate must be between 0 and 1")

    results = []
    total = 0
    for item in items:
        price = item["price"]
        quantity = int(item["quantity"])
        item_subtotal = price * quantity
        item_total_with_tax = calculate_total(price, quantity, tax_rate)
        results.append({
            "name": item.get("name", ""),
            "subtotal": item_subtotal,
            "total_with_tax": item_total_with_tax,
        })
        total += item_total_with_tax

    return {
        "items": results,
        "grand_total": round(total, 2),
    }


def main():
    print(calculate_total(1000, 2, 0.1))


if __name__ == "__main__":
    main()
