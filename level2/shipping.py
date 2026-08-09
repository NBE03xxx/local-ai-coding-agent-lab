from decimal import Decimal

from config import FREE_SHIPPING_THRESHOLD, STANDARD_SHIPPING


def shipping_cost(merchandise_amount: Decimal) -> Decimal:
    if merchandise_amount >= FREE_SHIPPING_THRESHOLD:
        return Decimal("0.00")
    return STANDARD_SHIPPING
