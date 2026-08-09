from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from enum import Enum


class OrderStatus(Enum):
    PENDING = "pending"
    PAID = "paid"
    CANCELLED = "cancelled"
    REFUNDED = "refunded"
    EXPIRED = "expired"


@dataclass
class Product:
    product_id: str
    name: str
    price: Decimal
    stock: int


@dataclass
class Coupon:
    code: str
    rate: Decimal
    expires_at: datetime


@dataclass
class OrderItem:
    product_id: str
    quantity: int
    unit_price: Decimal
    subtotal: Decimal


@dataclass
class Order:
    order_id: str
    customer_id: str
    items: list
    subtotal: Decimal
    discount: Decimal
    tax: Decimal
    shipping: Decimal
    total: Decimal
    status: OrderStatus = OrderStatus.PENDING
    created_at: datetime | None = None
    paid_at: datetime | None = None
    refunded_at: datetime | None = None
    payment_id: str | None = None
    refund_id: str | None = None
    reserved: bool = True
    points_awarded: bool = False
    checkout_key: str | None = None
