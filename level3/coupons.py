from datetime import date
from decimal import Decimal

from models import Coupon
from money import money, percentage
from validators import validate_coupon


def find_coupon(
    coupons: list[Coupon],
    code: str,
    today: date,
) -> Coupon | None:
    normalized = code.strip().lower()

    for coupon in coupons:
        if coupon.code.lower() == normalized:
            validate_coupon(coupon)
            if coupon.expires_on >= today:
                return coupon
            return None

    return None


def coupon_discount(
    amount: Decimal,
    coupon: Coupon | None,
) -> Decimal:
    if coupon is None:
        return Decimal("0.00")

    return percentage(amount, coupon.discount_rate)


def apply_coupon(
    amount: Decimal,
    coupon: Coupon | None,
) -> Decimal:
    discount = coupon_discount(amount, coupon)
    return money(max(Decimal("0.00"), amount - discount))
