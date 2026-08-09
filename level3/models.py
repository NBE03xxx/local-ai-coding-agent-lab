from dataclasses import dataclass
from datetime import date
from decimal import Decimal
from typing import Literal


Membership = Literal["standard", "silver", "gold"]


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    unit_price: Decimal


@dataclass(frozen=True)
class Customer:
    customer_id: str
    name: str
    membership: Membership


@dataclass(frozen=True)
class Coupon:
    code: str
    discount_rate: Decimal
    expires_on: date


@dataclass(frozen=True)
class OrderItem:
    product: Product
    quantity: int
