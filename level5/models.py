from dataclasses import dataclass
from decimal import Decimal
from enum import Enum


class OrderStatus(str, Enum):
    PENDING = "PENDING"
    RESERVED = "RESERVED"
    PAID = "PAID"
    CANCELLED = "CANCELLED"


@dataclass
class Product:
    product_id: str
    name: str
    price: Decimal


@dataclass
class Order:
    order_id: str
    customer_id: str
    items: list[tuple[str, int]]
    total: Decimal
    status: OrderStatus = OrderStatus.PENDING
