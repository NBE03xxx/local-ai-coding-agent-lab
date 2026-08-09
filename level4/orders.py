import uuid
from models import Order


class OrderRepository:
    def __init__(self):
        self.orders = {}

    def create(self, customer_id, items, subtotal, discount, total,
               payment_status, reserved_inventory):
        order_id = str(uuid.uuid4())

        order = Order(
            order_id=order_id,
            customer_id=customer_id,
            items=list(items),
            subtotal=subtotal,
            discount=discount,
            total=total,
            payment_status=payment_status,
            status="completed",
            reserved_inventory=dict(reserved_inventory),
        )

        self.orders[order_id] = order
        return order

    def get(self, order_id):
        order = self.orders.get(order_id)

        if order is None:
            raise ValueError("unknown order")

        return order
