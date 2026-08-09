from datetime import datetime, timedelta
from decimal import Decimal

import pytest

from models import Coupon, Product, OrderStatus
from payment import PaymentGateway
from service import OrderService


def make_service():
    products = [
        Product("A", "Apple", Decimal("50.00"), 10),
        Product("B", "Book", Decimal("20.00"), 5),
    ]

    coupons = [
        Coupon(
            "SAVE10",
            Decimal("10"),
            datetime(2030, 12, 31),
        )
    ]

    customers = {
        "standard": {
            "name": "Standard",
            "membership": "standard",
        },
        "gold": {
            "name": "Gold",
            "membership": "gold",
        },
    }

    return OrderService(
        products,
        coupons,
        customers,
        PaymentGateway(),
        now=lambda: datetime(2029, 1, 1),
    )


def test_create_order():
    service = make_service()

    order = service.create_order(
        "standard",
        [("A", 1)],
    )

    assert order.subtotal == Decimal("50.00")
    assert order.tax == Decimal("5.00")
    assert order.shipping == Decimal("8.00")
    assert order.total == Decimal("63.00")


def test_gold_order():
    service = make_service()

    order = service.create_order(
        "gold",
        [("A", 2)],
    )

    assert order.shipping == Decimal("0.00")
    assert order.total == Decimal("104.50")


def test_coupon():
    service = make_service()

    order = service.create_order(
        "standard",
        [("A", 2)],
        coupon_code="save10",
    )

    assert order.discount == Decimal("10.00")
    assert order.total == Decimal("99.00")


def test_payment_idempotent():
    service = make_service()

    order = service.create_order(
        "standard",
        [("A", 1)],
    )

    first = service.pay_order(order.order_id)
    second = service.pay_order(order.order_id)

    assert first.payment_id == second.payment_id
    assert order.status == OrderStatus.PAID


def test_refund_idempotent():
    service = make_service()

    order = service.create_order(
        "standard",
        [("A", 1)],
    )

    service.pay_order(order.order_id)
    service.refund_order(order.order_id)
    service.refund_order(order.order_id)

    assert order.status == OrderStatus.REFUNDED
    assert service.inventory.available("A") == 10


def test_expiry():
    service = make_service()

    order = service.create_order(
        "standard",
        [("A", 1)],
    )

    service.now = lambda: (
        order.created_at + timedelta(seconds=300)
    )

    service.expire_orders()

    assert order.status == OrderStatus.EXPIRED
    assert service.inventory.available("A") == 10

    with pytest.raises(ValueError):
        service.pay_order(order.order_id)


def test_price_cache_invalidation():
    service = make_service()

    order1 = service.create_order(
        "standard",
        [("A", 1)],
    )

    assert order1.items[0].unit_price == Decimal("50.00")

    service.update_product_price(
        "A",
        Decimal("80.00"),
    )

    order2 = service.create_order(
        "standard",
        [("A", 1)],
    )

    assert order2.items[0].unit_price == Decimal("80.00")


def test_checkout_idempotency():
    service = make_service()

    first = service.create_order(
        "standard",
        [("A", 1)],
        checkout_key="REQ-1",
    )

    second = service.create_order(
        "standard",
        [("A", 1)],
        checkout_key="REQ-1",
    )

    assert first.order_id == second.order_id
    assert service.inventory.available("A") == 9


def test_outbox():
    service = make_service()

    order = service.create_order(
        "standard",
        [("A", 1)],
    )

    service.pay_order(order.order_id)

    assert service.points.balance("standard") == 0

    service.process_outbox()

    assert service.points.balance("standard") == order.total
    assert service.ledger.total("sale") == order.total


def test_shipping_threshold_uses_subtotal_not_merchandise():
    """Regression: shipping free threshold must be checked against subtotal,
    not post-discount merchandise amount (Rules 23-24).

    With SAVE10 coupon on 2x A(50.00):
      subtotal = 100.00 -> meets standard free threshold of 100.00
      merchandise after 10% discount = 90.00 (would NOT meet threshold)
    Shipping must be free because the subtotal meets the threshold."""
    service = make_service()

    order = service.create_order(
        "standard",
        [("A", 2)],
        coupon_code="SAVE10",
    )

    assert order.subtotal == Decimal("100.00")
    assert order.discount == Decimal("10.00")
    merchandise = order.subtotal - order.discount
    assert merchandise == Decimal("90.00")
    assert order.shipping == Decimal("0.00"), (
        "Shipping should be free because subtotal(100) >= threshold(100), "
        "even though merchandise(90) < threshold"
    )
    tax = merchandise * Decimal("10") / Decimal("100")
    assert order.tax == Decimal("9.00")
    assert order.total == Decimal("99.00")


def test_shipping_threshold_below_with_discount():
    """When subtotal is below the threshold, discount should not affect
    shipping calculation (shipping remains charged)."""
    service = make_service()

    # 1x A(50) -> subtotal=50, well below threshold of 100
    order = service.create_order(
        "standard",
        [("A", 1)],
        coupon_code="SAVE10",
    )

    assert order.subtotal == Decimal("50.00")
    discount = Decimal("50.00") * Decimal("10") / Decimal("100")
    assert order.discount == Decimal("5.00")
    merchandise = order.subtotal - order.discount
    assert merchandise == Decimal("45.00")
    assert order.shipping == Decimal("8.00"), (
        "Shipping should be charged because subtotal(50) < threshold(100)"
    )


def test_gold_shipping_threshold_with_discount():
    """Gold free threshold (75.00) with discount: verify subtotal-based check."""
    service = make_service()

    # 2x A(50) -> subtotal=100, gold discount 5% -> merchandise=95
    # Gold threshold is 75. Both subtotal and merchandise exceed it,
    # so shipping should be free regardless of which we use.
    order = service.create_order(
        "gold",
        [("A", 2)],
    )

    assert order.shipping == Decimal("0.00")
    assert order.total == Decimal("104.50")
