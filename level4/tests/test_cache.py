from decimal import Decimal

import pytest

from cache import ProductPriceCache


def test_cache():
    cache = ProductPriceCache()

    cache.set("A", Decimal("10.00"))

    assert cache.get("A") == Decimal("10.00")


def test_invalidate():
    cache = ProductPriceCache()

    cache.set("A", Decimal("10.00"))
    cache.invalidate("A")

    assert cache.get("A") is None


def test_price_update_invalidates_cache():
    from models import Product, Customer
    from repository import ProductRepository, CustomerRepository, CouponRepository
    from inventory import Inventory
    from payment import PaymentProcessor
    from service import OrderService

    products = ProductRepository([
        Product("A", "Apple", Decimal("10.00")),
    ])
    customers = CustomerRepository([
        Customer("c1", "Alice"),
    ])
    inventory = Inventory({"A": 10})
    cache = ProductPriceCache()
    service = OrderService(
        products, customers, CouponRepository([]),
        inventory, cache, PaymentProcessor(),
    )

    order1 = service.create_order("c1", [("A", 1)])
    assert order1.subtotal == Decimal("10.00")

    service.update_product_price("A", Decimal("20.00"))

    cached = cache.get("A")
    if cached is not None:
        assert cached == Decimal("20.00"), "cached price must be updated after invalidation"

    order2 = service.create_order("c1", [("A", 1)])
    assert order2.subtotal == Decimal("20.00"), \
        "order after price update must use new price, not stale cache"


def test_cache_consistent_after_price_update():
    from models import Product, Customer
    from repository import ProductRepository, CustomerRepository, CouponRepository
    from inventory import Inventory
    from payment import PaymentProcessor
    from service import OrderService

    products = ProductRepository([
        Product("A", "Apple", Decimal("10.00")),
    ])
    customers = CustomerRepository([
        Customer("c1", "Alice"),
    ])
    inventory = Inventory({"A": 10})
    cache = ProductPriceCache()
    service = OrderService(
        products, customers, CouponRepository([]),
        inventory, cache, PaymentProcessor(),
    )

    _ = service.create_order("c1", [("A", 1)])

    products.update_price("A", Decimal("30.00"))
    service.cache.invalidate("A")

    order = service.create_order("c1", [("A", 1)])
    assert order.subtotal == Decimal("30.00"), \
        "cache must reflect updated product price"


def test_negative_price_rejected():
    from models import Product
    from repository import ProductRepository

    products = ProductRepository([
        Product("A", "Apple", Decimal("10.00")),
    ])

    with pytest.raises(ValueError):
        products.update_price("A", Decimal("-5.00"))


def test_cache_invalidate_nonexistent():
    cache = ProductPriceCache()

    cache.invalidate("NONEXISTENT")
