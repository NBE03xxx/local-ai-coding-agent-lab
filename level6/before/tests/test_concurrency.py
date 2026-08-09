from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal

from models import Product
from payment import PaymentGateway
from service import OrderService


def test_concurrent_inventory():
    service = OrderService(
        [
            Product(
                "A",
                "Apple",
                Decimal("10.00"),
                5,
            )
        ],
        [],
        {
            "C": {
                "name": "Customer",
                "membership": "standard",
            }
        },
        PaymentGateway(),
    )

    def create():
        try:
            service.create_order(
                "C",
                [("A", 1)],
            )
            return True
        except ValueError:
            return False

    with ThreadPoolExecutor(max_workers=10) as executor:
        results = list(
            executor.map(
                lambda _: create(),
                range(10),
            )
        )

    assert sum(results) == 5
    assert service.inventory.available("A") == 0


def test_concurrent_payment():
    service = OrderService(
        [
            Product(
                "A",
                "Apple",
                Decimal("10.00"),
                10,
            )
        ],
        [],
        {
            "C": {
                "name": "Customer",
                "membership": "standard",
            }
        },
        PaymentGateway(),
    )

    order = service.create_order(
        "C",
        [("A", 1)],
    )

    def pay():
        return service.pay_order(
            order.order_id
        ).payment_id

    with ThreadPoolExecutor(max_workers=8) as executor:
        results = list(
            executor.map(
                lambda _: pay(),
                range(8),
            )
        )

    assert len(set(results)) == 1
