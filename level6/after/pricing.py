from decimal import Decimal
from config import GOLD_DISCOUNT
from money import money, percentage


def final_merchandise_amount(subtotal, ordinary_rate, membership, coupon):
    ordinary = percentage(subtotal, ordinary_rate)
    after_ordinary = money(max(Decimal("0.00"), subtotal - ordinary))

    membership_discount = (
        percentage(after_ordinary, GOLD_DISCOUNT)
        if membership == "gold"
        else Decimal("0.00")
    )

    after_membership = money(
        max(Decimal("0.00"), after_ordinary - membership_discount)
    )

    coupon_discount = (
        percentage(after_membership, coupon.rate)
        if coupon is not None
        else Decimal("0.00")
    )

    final = money(
        max(Decimal("0.00"), after_membership - coupon_discount)
    )

    return final, money(
        ordinary + membership_discount + coupon_discount
    )
