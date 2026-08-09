from decimal import Decimal


def build_report(
    *,
    subtotal: Decimal,
    ordinary_discount: Decimal,
    membership_discount: Decimal,
    coupon_discount: Decimal,
    discounted_total: Decimal,
    tax: Decimal,
    shipping: Decimal,
    total: Decimal,
) -> dict:
    return {
        "subtotal": subtotal,
        "ordinary_discount": ordinary_discount,
        "membership_discount": membership_discount,
        "coupon_discount": coupon_discount,
        "discounted_total": discounted_total,
        "tax": tax,
        "shipping": shipping,
        "total": total,
    }
