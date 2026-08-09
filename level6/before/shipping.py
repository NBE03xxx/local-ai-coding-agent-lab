from decimal import Decimal
from config import (
    GOLD_FREE_THRESHOLD,
    STANDARD_FREE_THRESHOLD,
    STANDARD_SHIPPING,
)


def shipping_cost(amount, membership):
    threshold = (
        GOLD_FREE_THRESHOLD
        if membership == "gold"
        else STANDARD_FREE_THRESHOLD
    )

    return (
        Decimal("0.00")
        if amount >= threshold
        else STANDARD_SHIPPING
    )
