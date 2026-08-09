from decimal import Decimal

from models import Coupon, Customer, OrderItem, Product


def validate_product(product: Product) -> None:
    if not product.sku:
        raise ValueError("product sku must not be empty")
    if not product.name:
        raise ValueError("product name must not be empty")
    if product.unit_price < Decimal("0"):
        raise ValueError("product price must be non-negative")


def validate_customer(customer: Customer) -> None:
    if not customer.customer_id:
        raise ValueError("customer id must not be empty")
    if customer.membership not in {"standard", "silver", "gold"}:
        raise ValueError("invalid membership")


def validate_order_item(item: OrderItem) -> None:
    validate_product(item.product)
    if not isinstance(item.quantity, int) or isinstance(item.quantity, bool):
        raise ValueError("quantity must be an integer")
    if item.quantity <= 0:
        raise ValueError("quantity must be positive")


def validate_coupon(coupon: Coupon) -> None:
    if not coupon.code:
        raise ValueError("coupon code must not be empty")
    if not (Decimal("0") <= coupon.discount_rate <= Decimal("100")):
        raise ValueError("coupon discount rate must be between 0 and 100")
