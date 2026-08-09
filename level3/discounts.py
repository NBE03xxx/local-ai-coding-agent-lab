from decimal import Decimal

from config import GOLD_DISCOUNT, SILVER_DISCOUNT
from models import Customer
from money import money, percentage


def percentage_discount(amount: Decimal, rate: Decimal) -> Decimal:
    if not (Decimal("0") <= rate <= Decimal("100")):
        raise ValueError("discount rate must be between 0 and 100")
    return percentage(amount, rate)


def membership_rate(customer: Customer) -> Decimal:
    if customer.membership == "gold":
        return GOLD_DISCOUNT
    if customer.membership == "silver":
        return SILVER_DISCOUNT
    return Decimal("0")


def membership_discount(amount: Decimal, customer: Customer) -> Decimal:
    return percentage(amount, membership_rate(customer))


def apply_discount(amount: Decimal, discount: Decimal) -> Decimal:
    return money(max(Decimal("0.00"), amount - discount))
