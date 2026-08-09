from decimal import Decimal
from datetime import datetime, timedelta

import pytest

from models import Product, Customer, Coupon
from repository import ProductRepository, CustomerRepository, CouponRepository
from inventory import Inventory
from cache import ProductPriceCache
from payment import PaymentProcessor
from service import OrderService


@pytest.fixture
def service():
    products = ProductRepository([
        Product("A", "Apple", Decimal("50.00")),
        Product("B", "Book", Decimal("20.00")),
    ])

    customers = CustomerRepository([
        Customer("c1", "Alice", Decimal("10")),
        Customer("fail", "Failure", Decimal("0")),
    ])

    coupons = CouponRepository([
        Coupon(
            "SAVE10",
            Decimal("10"),
            datetime.now() + timedelta(days=1),
        ),
    ])

    inventory = Inventory({
        "A": 10,
        "B": 10,
    })

    return OrderService(
        products,
        customers,
        coupons,
        inventory,
        ProductPriceCache(),
        PaymentProcessor({"fail"}),
    )


def test_create_order(service):
    order = service.create_order(
        "c1",
        [("A", 2)],
    )

    assert order.subtotal == Decimal("100.00")
    assert order.discount == Decimal("10.00")
    assert order.total == Decimal("90.00")
    assert service.inventory.available("A") == 8


def test_coupon(service):
    order = service.create_order(
        "c1",
        [("A", 2)],
        "SAVE10",
    )

    assert order.discount == Decimal("19.00")
    assert order.total == Decimal("81.00")


def test_payment_failure_rolls_back_inventory(service):
    before = service.inventory.available("A")

    with pytest.raises(RuntimeError):
        service.create_order(
            "fail",
            [("A", 2)],
        )

    assert service.inventory.available("A") == before


def test_cancel_restores_inventory(service):
    order = service.create_order(
        "c1",
        [("A", 3)],
    )

    assert service.inventory.available("A") == 7

    service.cancel_order(order.order_id)

    assert service.inventory.available("A") == 10


def test_cannot_cancel_twice(service):
    order = service.create_order(
        "c1",
        [("A", 1)],
    )

    service.cancel_order(order.order_id)

    with pytest.raises(ValueError):
        service.cancel_order(order.order_id)


def test_discount_uses_decimal_not_int():
    from pricing import calculate_discount
    from money import money

    discount = calculate_discount(
        Decimal("100.00"),
        Decimal("10"),
    )

    assert isinstance(discount, Decimal), \
        "discount must be a Decimal"


def test_coupon_case_insensitive(service):
    order = service.create_order(
        "c1",
        [("A", 2)],
        "save10",
    )

    assert order.discount == Decimal("19.00")


def test_expired_coupon_not_applied():
    from models import Product, Customer, Coupon
    from repository import ProductRepository, CustomerRepository, CouponRepository
    from inventory import Inventory
    from cache import ProductPriceCache
    from payment import PaymentProcessor

    products = ProductRepository([
        Product("A", "Apple", Decimal("50.00")),
    ])
    customers = CustomerRepository([
        Customer("c1", "Alice", Decimal("10")),
    ])
    coupons = CouponRepository([
        Coupon(
            "EXPIRED",
            Decimal("20"),
            datetime.now() - timedelta(days=1),
        ),
    ])

    svc = OrderService(
        products, customers, coupons,
        Inventory({"A": 10}), ProductPriceCache(), PaymentProcessor(),
    )

    order = svc.create_order("c1", [("A", 2)], "EXPIRED")

    assert order.discount == Decimal("10.00"), \
        "expired coupon must not be applied"


def test_cancel_one_order_does_not_affect_another(service):
    order1 = service.create_order("c1", [("A", 1)])
    order2 = service.create_order("c1", [("B", 1)])

    assert service.inventory.available("A") == 9
    assert service.inventory.available("B") == 9

    service.cancel_order(order1.order_id)

    assert service.inventory.available("A") == 10
    assert service.inventory.available("B") == 9, \
        "cancelling order1 must not affect order2's inventory"


def test_cancelled_order_status(service):
    order = service.create_order("c1", [("A", 1)])
    assert order.status == "completed"

    result = service.cancel_order(order.order_id)
    assert result.status == "cancelled"


def test_successful_order_has_all_fields(service):
    order = service.create_order("c1", [("A", 2)])

    assert order.subtotal is not None
    assert order.discount is not None
    assert order.total is not None
    assert order.payment_status == "paid"
    assert order.reserved_inventory == {"A": 2}


def test_payment_failure_consistent_state(service):
    before_a = service.inventory.available("A")
    before_b = service.inventory.available("B")

    with pytest.raises(RuntimeError):
        service.create_order("fail", [("A", 3), ("B", 2)])

    assert service.inventory.available("A") == before_a, \
        "inventory for A must be restored after payment failure"
    assert service.inventory.available("B") == before_b, \
        "inventory for B must be restored after payment failure"


def test_order_items_are_copied(service):
    order = service.create_order("c1", [("A", 1)])

    original_items = [("A", 1)]
    assert order.items == original_items
    order.items.append(("Z", 99))
    assert len(original_items) == 1, \
        "order items must be a copy of the input"


def test_order_reserved_inventory_is_copied():
    from orders import OrderRepository

    repo = OrderRepository()
    reserved = {"A": 2}
    order = repo.create("c", [("A", 2)], Decimal("10"), Decimal("1"), Decimal("9"), "paid", reserved)

    reserved["A"] = 999
    assert order.reserved_inventory["A"] == 2, \
        "reserved_inventory must be a copy"
