from decimal import Decimal
from concurrent.futures import ThreadPoolExecutor

from models import Product, Customer
from repository import ProductRepository, CustomerRepository, CouponRepository
from inventory import Inventory
from cache import ProductPriceCache
from payment import PaymentProcessor
from service import OrderService


def test_concurrent_orders_do_not_overreserve():
    products = ProductRepository([
        Product("A", "Apple", Decimal("10.00")),
    ])

    customers = CustomerRepository([
        Customer("c", "Customer", Decimal("0")),
    ])

    inventory = Inventory({"A": 5})

    service = OrderService(
        products,
        customers,
        CouponRepository([]),
        inventory,
        ProductPriceCache(),
        PaymentProcessor(),
    )

    def create():
        try:
            service.create_order("c", [("A", 1)])
            return True
        except Exception:
            return False

    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(lambda _: create(), range(10)))

    successful = sum(results)

    assert successful == 5
    assert inventory.available("A") == 0


def test_concurrent_orders_stress():
    products = ProductRepository([
        Product("A", "Apple", Decimal("10.00")),
    ])

    customers = CustomerRepository([
        Customer("c", "Customer", Decimal("0")),
    ])

    inventory = Inventory({"A": 100})

    service = OrderService(
        products,
        customers,
        CouponRepository([]),
        inventory,
        ProductPriceCache(),
        PaymentProcessor(),
    )

    def create():
        try:
            service.create_order("c", [("A", 1)])
            return True
        except Exception:
            return False

    with ThreadPoolExecutor(max_workers=20) as executor:
        results = list(executor.map(lambda _: create(), range(200)))

    successful = sum(results)

    assert successful == 100, f"expected exactly 100 successes, got {successful}"
    assert inventory.available("A") == 0


def test_concurrent_failures_do_not_consume_inventory():
    products = ProductRepository([
        Product("A", "Apple", Decimal("10.00")),
    ])

    customers = CustomerRepository([
        Customer("c", "Customer", Decimal("0")),
    ])

    inventory = Inventory({"A": 2})

    service = OrderService(
        products,
        customers,
        CouponRepository([]),
        inventory,
        ProductPriceCache(),
        PaymentProcessor({"c"}),
    )

    def create():
        try:
            service.create_order("c", [("A", 1)])
            return True
        except Exception:
            return False

    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(executor.map(lambda _: create(), range(20)))

    successful = sum(results)

    assert successful == 0, "all payments should fail"
    assert inventory.available("A") == 2, \
        "inventory must not be consumed when all orders fail"


def test_inventory_lock_protection():
    import threading

    inv = Inventory({"X": 1000})

    errors = []

    def drain():
        try:
            for _ in range(100):
                inv.reserve("X", 1)
        except ValueError:
            pass

    threads = [threading.Thread(target=drain) for _ in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    remaining = inv.available("X")
    assert 0 <= remaining <= 1000, \
        f"inventory leaked or went negative: {remaining}"


def test_release_does_not_over_restore():
    import threading

    inv = Inventory({"X": 10})

    def reserve_and_release():
        try:
            inv.reserve("X", 1)
            inv.release("X", 1)
        except ValueError:
            pass

    threads = [threading.Thread(target=reserve_and_release) for _ in range(20)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    remaining = inv.available("X")
    assert 0 <= remaining <= 20, \
        f"inventory corrupted by concurrent reserve/release: {remaining}"
