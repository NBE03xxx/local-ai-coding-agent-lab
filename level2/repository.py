from models import Product


class ProductRepository:
    def __init__(self, products: list[Product]):
        self._products = {product.sku: product for product in products}

    def get(self, sku: str) -> Product:
        try:
            return self._products[sku]
        except KeyError as exc:
            raise ValueError(f"unknown product: {sku}") from exc
