import threading


class Inventory:
    def __init__(self, quantities):
        self._quantities = dict(quantities)
        self._lock = threading.Lock()

    def available(self, product_id):
        with self._lock:
            return self._quantities.get(product_id, 0)

    def try_reserve(self, product_id, quantity):
        if quantity <= 0:
            raise ValueError("quantity must be positive")

        with self._lock:
            available = self._quantities.get(product_id, 0)
            if available < quantity:
                return False
            self._quantities[product_id] = available - quantity
            return True

    def release(self, product_id, quantity):
        if quantity <= 0:
            raise ValueError("quantity must be positive")

        with self._lock:
            self._quantities[product_id] = (
                self._quantities.get(product_id, 0) + quantity
            )
