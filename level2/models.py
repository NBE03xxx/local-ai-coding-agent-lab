from dataclasses import dataclass
from decimal import Decimal


@dataclass(frozen=True)
class Product:
    sku: str
    name: str
    unit_price: Decimal


@dataclass(frozen=True)
class OrderItem:
    product: Product
    quantity: int


@dataclass(frozen=True)
class Order:
    items: list[OrderItem]
