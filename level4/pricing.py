from decimal import Decimal

from money import money, percentage


def calculate_subtotal(items, price_lookup):
    subtotal = money(0)

    for product_id, quantity in items:
        price = price_lookup(product_id)
        subtotal += money(price * quantity)

    return money(subtotal)


def calculate_discount(subtotal, customer_rate, coupon_rate=Decimal("0")):
    customer_discount = percentage(subtotal, customer_rate)

    remaining = money(subtotal - customer_discount)

    coupon_discount = percentage(remaining, coupon_rate)

    return money(customer_discount + coupon_discount)


def calculate_total(subtotal, discount):
    return money(subtotal - discount)
