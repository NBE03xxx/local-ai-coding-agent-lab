import threading


class Inventory:
    def __init__(self, quantities=None):
        self.quantities = dict(quantities or {})
        self._lock = threading.Lock()

    def available(self, product_id):
        with self._lock:
            return self.quantities.get(product_id, 0)

    def try_reserve(self, product_id, quantity):
        """Atomically check and reserve inventory. Returns True on success."""
        if quantity <= 0:
            raise ValueError("quantity must be positive")

        with self._lock:
            current = self.quantities.get(product_id, 0)

            if current < quantity:
                return False

            self.quantities[product_id] -= quantity

            return True

    def reserve(self, product_id, quantity):
        """Backward-compatible wrapper that raises on failure."""
        if not self.try_reserve(product_id, quantity):
            raise ValueError("insufficient inventory")

    def release(self, product_id, quantity):
        with self._lock:
            self.quantities[product_id] = (
                self.quantities.get(product_id, 0) + quantity
            )
