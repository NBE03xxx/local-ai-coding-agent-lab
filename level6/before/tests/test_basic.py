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
