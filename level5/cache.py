class ProductPriceCache:
    def __init__(self):
        self._data = {}

    def get(self, product_id):
        return self._data.get(product_id)

    def set(self, product_id, price):
        self._data[product_id] = price

    def invalidate(self, product_id):
        self._data.pop(product_id, None)
