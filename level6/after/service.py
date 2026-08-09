from datetime import datetime
from decimal import Decimal
from threading import RLock
import uuid

from cache import CustomerCache, PriceCache
from config import ORDER_EXPIRY_SECONDS, TAX_RATE
from events import EventProcessor
from inventory import Inventory
from ledger import Ledger
from models import Order, OrderItem, OrderStatus
from orders import expire, mark_paid, mark_refunded
from outbox import Outbox
from payment import PaymentGateway
from points import PointsLedger
from pricing import final_merchandise_amount
from repository import CouponRepository, OrderRepository, ProductRepository
from shipping import shipping_cost
from validators import validate_order_items, validate_rate


class OrderService:
    def __init__(self, products, coupons, customers, payment=None, now=None):
        self.products = ProductRepository(products)
        self.inventory = Inventory(products)
        self.coupons = CouponRepository(coupons)
        self.orders = OrderRepository()
        self.payment = payment or PaymentGateway()
        self.customers = customers
        self.now = now

        self.cache = PriceCache()
        self.customer_cache = CustomerCache()
        self.points = PointsLedger()
        self.ledger = Ledger()
        self.outbox = Outbox()
        self.events = EventProcessor(self.points, self.ledger)

        self._lock = RLock()

    def _now(self):
        return self.now() if self.now else datetime.now()

    def _customer(self, customer_id):
        customer = self.customer_cache.get(customer_id)
        if customer is not None:
            return dict(customer)

        customer = self.customers.get(customer_id)
        if customer is None:
            raise ValueError("unknown customer")

        self.customer_cache.set(customer_id, customer)
        return dict(customer)

    def _price(self, product_id):
        cached = self.cache.get(product_id)
        if cached is not None:
            return cached

        price = self.products.get(product_id).price
        self.cache.set(product_id, price)
        return price

    def create_order(
        self,
        customer_id,
        items,
        ordinary_discount_rate=Decimal("0"),
        coupon_code=None,
        checkout_key=None,
    ):
        with self._lock:
            validate_order_items(items)
            validate_rate(ordinary_discount_rate)

            if checkout_key:
                existing = self.orders.find_by_checkout_key(checkout_key)
                if existing is not None:
                    return existing

            customer = self._customer(customer_id)
            now = self._now()
            coupon = self.coupons.find(coupon_code, now)

            order_items = []
            subtotal = Decimal("0.00")

            for product_id, quantity in items:
                price = self._price(product_id)
                line = price * quantity
                subtotal += line
                order_items.append(
                    OrderItem(
                        product_id,
                        quantity,
                        price,
                        line.quantize(Decimal("0.01")),
                    )
                )

            subtotal = subtotal.quantize(Decimal("0.01"))

            merchandise, discount = final_merchandise_amount(
                subtotal,
                ordinary_discount_rate,
                customer["membership"],
                coupon,
            )

            tax = (
                merchandise * TAX_RATE / Decimal("100")
            ).quantize(Decimal("0.01"))

            shipping = shipping_cost(
                subtotal,
                customer["membership"],
            )

            total = (
                merchandise + tax + shipping
            ).quantize(Decimal("0.01"))

            order = Order(
                order_id=str(uuid.uuid4()),
                customer_id=customer_id,
                items=order_items,
                subtotal=subtotal,
                discount=discount,
                tax=tax,
                shipping=shipping,
                total=total,
                created_at=now,
                checkout_key=checkout_key,
            )

            reserved = []

            try:
                for item in order.items:
                    self.inventory.reserve(
                        item.product_id,
                        item.quantity,
                    )
                    reserved.append(item)

                self.orders.add(order)
                return order

            except Exception:
                for item in reversed(reserved):
                    self.inventory.release(
                        item.product_id,
                        item.quantity,
                    )
                raise

    def pay_order(self, order_id):
        with self._lock:
            order = self.orders.get(order_id)
            now = self._now()

            if expire(order, now, ORDER_EXPIRY_SECONDS):
                if order.reserved:
                    for item in order.items:
                        self.inventory.release(
                            item.product_id,
                            item.quantity,
                        )
                    order.reserved = False
                raise ValueError("order expired")

            if order.status == OrderStatus.PAID:
                return order

            if order.status != OrderStatus.PENDING:
                raise ValueError("order cannot be paid")

            payment = self.payment.charge(
                order.order_id,
                order.total,
            )

            mark_paid(
                order,
                payment["payment_id"],
                now,
            )

            self.outbox.add(
                "order.paid",
                order.order_id,
                {
                    "customer_id": order.customer_id,
                    "amount": order.total,
                },
            )

            return order

    def refund_order(self, order_id):
        with self._lock:
            order = self.orders.get(order_id)

            if order.status == OrderStatus.REFUNDED:
                return order

            if order.status != OrderStatus.PAID:
                raise ValueError("order cannot be refunded")

            refund_id = self.payment.refund(order.order_id)

            mark_refunded(
                order,
                refund_id,
                self._now(),
            )

            if order.reserved:
                for item in order.items:
                    self.inventory.release(
                        item.product_id,
                        item.quantity,
                    )
                order.reserved = False

            self.outbox.add(
                "order.refunded",
                order.order_id,
                {
                    "customer_id": order.customer_id,
                    "amount": order.total,
                },
            )

            return order

    def expire_orders(self):
        with self._lock:
            now = self._now()

            for order in self.orders.all():
                if expire(
                    order,
                    now,
                    ORDER_EXPIRY_SECONDS,
                ):
                    if order.reserved:
                        for item in order.items:
                            self.inventory.release(
                                item.product_id,
                                item.quantity,
                            )
                        order.reserved = False

    def process_outbox(self):
        count = 0

        for event in self.outbox.pending():
            self.events.process(event)
            self.outbox.mark_published(event["event_id"])
            count += 1

        return count

    def update_product_price(self, product_id, price):
        self.products.update_price(product_id, price)
        self.cache.invalidate(product_id)

    def update_customer_membership(self, customer_id, membership):
        customer = self.customers.get(customer_id)
        if customer is None:
            raise ValueError("unknown customer")

        customer["membership"] = membership
        self.customer_cache.invalidate(customer_id)
