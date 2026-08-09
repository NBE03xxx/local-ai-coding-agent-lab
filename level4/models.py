from dataclasses import dataclass
from decimal import Decimal
from datetime import datetime


@dataclass
class Product:
    product_id: str
    name: str
    price: Decimal


@dataclass
class Customer:
    customer_id: str
    name: str
    discount_rate: Decimal = Decimal("0")


@dataclass
class Coupon:
    code: str
    discount_rate: Decimal
    expires_at: datetime


@dataclass
class Order:
    order_id: str
    customer_id: str
    items: list
    subtotal: Decimal
    discount: Decimal
    total: Decimal
    payment_status: str
    status: str
    reserved_inventory: dict
