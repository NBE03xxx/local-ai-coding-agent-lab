from concurrent.futures import ThreadPoolExecutor

from decimal import Decimal

from inventory import Inventory
from models import Product
from payment import PaymentGateway
from repository import OrderRepository, ProductRepository
from service import OrderService


def make_service(stock=5):
    products = ProductRepository([
        Product("A", "A", Decimal("10.00")),
    ])

    inventory = Inventory({"A": stock})
    orders = OrderRepository()
    payment = PaymentGateway()

    return OrderService(products, inventory, orders, payment)


def test_many_orders_do_not_overreserve():
    service = make_service(5)

    def create(i):
        try:
            service.create_order(
                f"O{i}",
                "C1",
                [("A", 1)],
            )
            return True
        except ValueError:
            return False

    with ThreadPoolExecutor(max_workers=20) as pool:
        results = list(pool.map(create, range(20)))

    assert sum(results) == 5
    assert service.inventory.available("A") == 0
