from decimal import Decimal

from utils import money, percentage


def discount_amount(subtotal: Decimal, discount_rate: Decimal) -> Decimal:
    if not (Decimal("0") <= discount_rate <= Decimal("100")):
        raise ValueError("discount rate must be between 0 and 100")
    return percentage(subtotal, discount_rate)


def discounted_amount(subtotal: Decimal, discount_rate: Decimal) -> Decimal:
    return money(subtotal - discount_amount(subtotal, discount_rate))
