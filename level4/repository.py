from models import Product, Customer, Coupon


class ProductRepository:
    def __init__(self, products=None):
        self.products = {p.product_id: p for p in (products or [])}

    def get(self, product_id):
        product = self.products.get(product_id)
        if product is None:
            raise ValueError(f"unknown product: {product_id}")
        return product

    def update_price(self, product_id, price):
        if price < 0:
            raise ValueError("price must be non-negative")
        self.get(product_id).price = price


class CustomerRepository:
    def __init__(self, customers=None):
        self.customers = {c.customer_id: c for c in (customers or [])}

    def get(self, customer_id):
        customer = self.customers.get(customer_id)
        if customer is None:
            raise ValueError(f"unknown customer: {customer_id}")
        return customer


class CouponRepository:
    def __init__(self, coupons=None):
        self.coupons = {c.code.upper(): c for c in (coupons or [])}

    def find(self, code):
        if not code:
            return None
        return self.coupons.get(code.upper())
