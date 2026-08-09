from datetime import date
from decimal import Decimal

from coupons import apply_coupon, coupon_discount, find_coupon
from discounts import (
    apply_discount,
    membership_discount,
    percentage_discount,
)
from money import money
from order import build_items
from pricing import merchandise_subtotal
from report import build_report
from repository import Repository
from shipping import shipping_cost
from tax import calculate_tax


def calculate_order(
    repository: Repository,
    customer_id: str,
    requested_items: list[tuple[str, int]],
    discount_rate: Decimal,
    tax_rate: Decimal,
    coupon_code: str | None = None,
    today: date | None = None,
) -> dict:
    customer = repository.customer(customer_id)
    items = build_items(repository, requested_items)

    subtotal = merchandise_subtotal(items)

    ordinary_discount = percentage_discount(
        subtotal,
        discount_rate,
    )
    amount_after_discount = apply_discount(
        subtotal,
        ordinary_discount,
    )

    member_discount = membership_discount(
        amount_after_discount,
        customer,
    )
    amount_after_membership = apply_discount(
        amount_after_discount,
        member_discount,
    )

    coupon = None
    if coupon_code:
        if today is None:
            today = date.today()

        coupon = find_coupon(
            repository.coupons,
            coupon_code,
            today,
        )

    final_merchandise_amount = apply_coupon(
        amount_after_membership,
        coupon,
    )

    coupon_amount = coupon_discount(
        amount_after_membership,
        coupon,
    )

    tax = calculate_tax(
        final_merchandise_amount,
        tax_rate,
    )

    shipping = shipping_cost(
        final_merchandise_amount,
        customer,
    )

    total = money(
        final_merchandise_amount + tax + shipping
    )

    return build_report(
        subtotal=subtotal,
        ordinary_discount=ordinary_discount,
        membership_discount=member_discount,
        coupon_discount=coupon_amount,
        discounted_total=final_merchandise_amount,
        tax=tax,
        shipping=shipping,
        total=total,
    )
