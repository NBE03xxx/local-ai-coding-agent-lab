from decimal import Decimal

from config import (
    GOLD_FREE_SHIPPING_THRESHOLD,
    STANDARD_FREE_SHIPPING_THRESHOLD,
    STANDARD_SHIPPING,
)
from models import Customer


def shipping_cost(
    merchandise_amount: Decimal,
    customer: Customer,
) -> Decimal:
    if customer.membership == "gold":
        threshold = GOLD_FREE_SHIPPING_THRESHOLD
    else:
        threshold = STANDARD_FREE_SHIPPING_THRESHOLD

    if merchandise_amount >= threshold:
        return Decimal("0.00")

    return STANDARD_SHIPPING
