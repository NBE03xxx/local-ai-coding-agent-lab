from decimal import Decimal

from pricing import calculate_subtotal, calculate_discount, calculate_total
from money import money
from orders import OrderRepository


class OrderService:
    def __init__(
        self,
        products,
        customers,
        coupons,
        inventory,
        cache,
        payments,
        orders=None,
    ):
        self.products = products
        self.customers = customers
        self.coupons = coupons
        self.inventory = inventory
        self.cache = cache
        self.payments = payments
        self.orders = orders or OrderRepository()

    def _price_lookup(self, product_id):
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
        coupon_code=None,
    ):
        if not items:
            raise ValueError("order must contain items")

        customer = self.customers.get(customer_id)

        quantities = {}

        for product_id, quantity in items:
            if quantity <= 0:
                raise ValueError("quantity must be positive")

            self.products.get(product_id)

            quantities[product_id] = (
                quantities.get(product_id, 0) + quantity
            )

        subtotal = calculate_subtotal(
            items,
            self._price_lookup,
        )

        coupon_rate = Decimal("0")

        if coupon_code:
            coupon = self.coupons.find(coupon_code)

            if coupon is not None:
                from datetime import datetime

                if coupon.expires_at >= datetime.now():
                    coupon_rate = coupon.discount_rate

        discount = calculate_discount(
            subtotal,
            customer.discount_rate,
            coupon_rate,
        )

        total = calculate_total(subtotal, discount)

        reserved = {}

        try:
            for product_id, quantity in quantities.items():
                ok = self.inventory.try_reserve(product_id, quantity)

                if not ok:
                    raise ValueError("insufficient inventory")

                reserved[product_id] = quantity

            payment = self.payments.charge(
                customer_id,
                total,
            )

            order = self.orders.create(
                customer_id,
                items,
                subtotal,
                discount,
                total,
                payment["status"],
                reserved,
            )

            return order

        except Exception:
            for product_id, quantity in reserved.items():
                self.inventory.release(product_id, quantity)

            raise

    def update_product_price(self, product_id, price):
        self.products.update_price(product_id, price)
        self.cache.invalidate(product_id)

    def cancel_order(self, order_id):
        order = self.orders.get(order_id)

        if order.status == "cancelled":
            raise ValueError("order already cancelled")

        if order.status != "completed":
            raise ValueError("order cannot be cancelled")

        for product_id, quantity in order.reserved_inventory.items():
            self.inventory.release(product_id, quantity)

        order.status = "cancelled"

        return order
