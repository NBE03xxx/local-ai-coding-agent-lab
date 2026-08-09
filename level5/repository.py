from models import Order, Product


class ProductRepository:
    def __init__(self, products):
        self._products = {p.product_id: p for p in products}

    def get(self, product_id):
        if product_id not in self._products:
            raise ValueError(f"unknown product: {product_id}")
        return self._products[product_id]

    def update_price(self, product_id, price):
        if price < 0:
            raise ValueError("price must be non-negative")
        self.get(product_id).price = price


class OrderRepository:
    def __init__(self):
        self._orders = {}

    def save(self, order):
        self._orders[order.order_id] = order

    def get(self, order_id):
        if order_id not in self._orders:
            raise ValueError(f"unknown order: {order_id}")
        return self._orders[order_id]

    def all(self):
        return list(self._orders.values())
