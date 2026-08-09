from threading import RLock


class Inventory:
    def __init__(self, products):
        self._stock = {p.product_id: p.stock for p in products}
        self._lock = RLock()

    def available(self, product_id):
        with self._lock:
            return self._stock.get(product_id, 0)

    def reserve(self, product_id, quantity):
        with self._lock:
            available = self._stock.get(product_id, 0)
            if available < quantity:
                raise ValueError("insufficient stock")
            self._stock[product_id] = available - quantity

    def release(self, product_id, quantity):
        with self._lock:
            self._stock[product_id] = self._stock.get(product_id, 0) + quantity
