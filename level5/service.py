from decimal import Decimal
import threading

from cache import ProductPriceCache
from config import MAX_PAYMENT_RETRIES
from models import Order, OrderStatus
from money import money
from payment import PermanentPaymentError, TemporaryPaymentError
from pricing import calculate_total
from validators import validate_items


class OrderService:
    def __init__(self, products, inventory, orders, payment):
        self.products = products
        self.inventory = inventory
        self.orders = orders
        self.payment = payment
        self.cache = ProductPriceCache()
        self._lock = threading.Lock()

    def _price_product(self, product_id):
        cached = self.cache.get(product_id)

        if cached is not None:
            return cached

        price = self.products.get(product_id).price
        self.cache.set(product_id, price)
        return price

    def _calculate_total(self, items):
        total = Decimal("0.00")

        for product_id, quantity in items:
            price = self._price_product(product_id)
            total += price * Decimal(quantity)

        return money(total)

    def update_product_price(self, product_id, price):
        self.products.update_price(product_id, price)
        self.cache.invalidate(product_id)

    def create_order(self, order_id, customer_id, items):
        validate_items(items)

        total = self._calculate_total(items)

        for product_id, quantity in items:
            if not self.inventory.try_reserve(product_id, quantity):
                raise ValueError("insufficient inventory")

        order = Order(
            order_id=order_id,
            customer_id=customer_id,
            items=list(items),
            total=total,
            status=OrderStatus.RESERVED,
        )

        self.orders.save(order)
        return order

    def pay_order(self, order_id):
        order = self.orders.get(order_id)

        if order.status == OrderStatus.PAID:
            return order

        if order.status != OrderStatus.RESERVED:
            raise ValueError("order is not payable")

        for attempt in range(MAX_PAYMENT_RETRIES):
            try:
                self.payment.charge(order.order_id, order.total)
                order.status = OrderStatus.PAID
                self.orders.save(order)
                return order

            except TemporaryPaymentError:
                if attempt == MAX_PAYMENT_RETRIES - 1:
                    self._release_inventory(order)
                    order.status = OrderStatus.CANCELLED
                    self.orders.save(order)
                    raise

            except PermanentPaymentError:
                self._release_inventory(order)
                order.status = OrderStatus.CANCELLED
                self.orders.save(order)
                raise

    def cancel_order(self, order_id):
        order = self.orders.get(order_id)

        if order.status == OrderStatus.PAID:
            raise ValueError("paid order cannot be cancelled")

        if order.status == OrderStatus.CANCELLED:
            raise ValueError("order already cancelled")

        self._release_inventory(order)
        order.status = OrderStatus.CANCELLED
        self.orders.save(order)

    def _release_inventory(self, order):
        for product_id, quantity in order.items:
            self.inventory.release(product_id, quantity)
