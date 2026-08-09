from threading import RLock


class ProductRepository:
    def __init__(self, products=None):
        self._products = {p.product_id: p for p in (products or [])}
        self._lock = RLock()

    def get(self, product_id):
        with self._lock:
            product = self._products.get(product_id)
            if product is None:
                raise ValueError("unknown product")
            return product

    def update_price(self, product_id, price):
        if price < 0:
            raise ValueError("negative price")
        with self._lock:
            if product_id not in self._products:
                raise ValueError("unknown product")
            self._products[product_id].price = price


class CouponRepository:
    def __init__(self, coupons=None):
        self._coupons = {c.code.upper(): c for c in (coupons or [])}

    def find(self, code, now):
        if not code:
            return None
        coupon = self._coupons.get(code.strip().upper())
        if coupon is None:
            return None
        if now >= coupon.expires_at:
            return None
        return coupon


class OrderRepository:
    def __init__(self):
        self._orders = {}
        self._keys = {}
        self._lock = RLock()

    def add(self, order):
        with self._lock:
            self._orders[order.order_id] = order
            if order.checkout_key:
                self._keys[order.checkout_key] = order.order_id

    def get(self, order_id):
        with self._lock:
            order = self._orders.get(order_id)
            if order is None:
                raise ValueError("unknown order")
            return order

    def find_by_checkout_key(self, key):
        with self._lock:
            order_id = self._keys.get(key)
            return self._orders.get(order_id) if order_id else None

    def all(self):
        with self._lock:
            return list(self._orders.values())
