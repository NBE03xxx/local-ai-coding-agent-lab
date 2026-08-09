from models import OrderStatus


def summarize_orders(orders):
    result = {
        "pending": 0,
        "reserved": 0,
        "paid": 0,
        "cancelled": 0,
        "total": 0,
    }

    for order in orders:
        result[order.status.value.lower()] += 1
        result["total"] += 1

    return result
