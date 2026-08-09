from models import Coupon, Customer, Product


class Repository:
    def __init__(
        self,
        products: list[Product],
        customers: list[Customer],
        coupons: list[Coupon],
    ):
        self.products = {
            product.sku: product
            for product in products
        }
        self.customers = {
            customer.customer_id: customer
            for customer in customers
        }
        self.coupons = coupons

    def product(self, sku: str) -> Product:
        try:
            return self.products[sku]
        except KeyError as exc:
            raise ValueError(f"unknown product: {sku}") from exc

    def customer(self, customer_id: str) -> Customer:
        try:
            return self.customers[customer_id]
        except KeyError as exc:
            raise ValueError(
                f"unknown customer: {customer_id}"
            ) from exc
