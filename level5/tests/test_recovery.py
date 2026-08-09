from decimal import Decimal

from inventory import Inventory
from models import Product
from payment import PaymentGateway
from repository import OrderRepository, ProductRepository
from service import OrderService


def make_service():
    products = ProductRepository([
        Product("A", "A", Decimal("10.00")),
    ])

    inventory = Inventory({"A": 10})
    orders = OrderRepository()
    payment = PaymentGateway()

    return OrderService(products, inventory, orders, payment)


def test_order_items_are_copied():
    service = make_service()

    items = [("A", 2)]

    order = service.create_order(
        "O1",
        "C1",
        items,
    )

    items.append(("A", 1))

    assert order.items == [("A", 2)]
