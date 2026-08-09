from decimal import Decimal

import pytest

from inventory import Inventory
from models import OrderStatus, Product
from payment import PaymentGateway
from repository import OrderRepository, ProductRepository
from service import OrderService


@pytest.fixture
def service():
    products = ProductRepository([
        Product("A", "A", Decimal("10.00")),
        Product("B", "B", Decimal("20.00")),
    ])

    inventory = Inventory({
        "A": 10,
        "B": 10,
    })

    orders = OrderRepository()
    payment = PaymentGateway()

    return OrderService(products, inventory, orders, payment)


def test_create_order(service):
    order = service.create_order(
        "O1",
        "C1",
        [("A", 2)],
    )

    assert order.status == OrderStatus.RESERVED
    assert order.total == Decimal("20.00")
    assert service.inventory.available("A") == 8


def test_payment(service):
    service.create_order(
        "O1",
        "C1",
        [("A", 2)],
    )

    order = service.pay_order("O1")

    assert order.status == OrderStatus.PAID
    assert service.payment.charges["O1"] == Decimal("20.00")


def test_idempotent_payment(service):
    service.create_order(
        "O1",
        "C1",
        [("A", 2)],
    )

    service.pay_order("O1")
    service.pay_order("O1")

    assert service.payment.attempts["O1"] == 1
    assert service.inventory.available("A") == 8


def test_cancel_releases_inventory(service):
    service.create_order(
        "O1",
        "C1",
        [("A", 2)],
    )

    service.cancel_order("O1")

    assert service.inventory.available("A") == 10
    assert service.orders.get("O1").status == OrderStatus.CANCELLED


def test_paid_order_cannot_cancel(service):
    service.create_order(
        "O1",
        "C1",
        [("A", 2)],
    )

    service.pay_order("O1")

    with pytest.raises(ValueError):
        service.cancel_order("O1")


def test_price_update_invalidates_cache(service):
    service.create_order(
        "O1",
        "C1",
        [("A", 1)],
    )

    service.cancel_order("O1")

    service.update_product_price(
        "A",
        Decimal("15.00"),
    )

    order = service.create_order(
        "O2",
        "C1",
        [("A", 1)],
    )

    assert order.total == Decimal("15.00")
