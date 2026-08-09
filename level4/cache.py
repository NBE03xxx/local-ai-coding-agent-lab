class ProductPriceCache:
    def __init__(self):
        self._prices = {}

    def get(self, product_id):
        return self._prices.get(product_id)

    def set(self, product_id, price):
        self._prices[product_id] = price

    def invalidate(self, product_id):
        self._prices.pop(product_id, None)

    def clear(self):
        self._prices.clear()
