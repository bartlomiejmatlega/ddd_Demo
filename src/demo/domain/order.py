from math import dist
from typing import Protocol
from uuid import UUID
from dataclasses import dataclass
from demo.domain.product import ProductId, ProductSku
from demo.domain.common import AggregateRoot, Entity

# Value Objects

@dataclass(frozen=True)
class OrderId:
    value: UUID

@dataclass(frozen=True)
class OrderLineId:
    value: UUID

@dataclass(frozen=True)
class Money:
    value: float
    currency: str

# Entities

@dataclass
class OrderLine(Entity):
    id: OrderLineId
    product_id: ProductId
    product_name: str
    quantity: int
    unit_price: Money
    total_price: Money | None = None

@dataclass
class Order(AggregateRoot):
    id: OrderId
    order_lines: dict[OrderLineId, OrderLine]
    shipping_price: Money
    total_price: Money | None = None

    def add_order_line(self, order_line: OrderLine):
        for ol in self.order_lines.values():
            if ol.product_id == order_line.product_id:
                raise ValueError(f"Order line with product_id {order_line.product_id} already exists in order.")

        self.order_lines[order_line.id] = order_line

    def remove_order_line(self, order_line_id: OrderLineId):
        if order_line_id in self.order_lines:
            del self.order_lines[order_line_id]
        else:
            raise ValueError(f"Order line with id {order_line_id} not found")

    def update_order_line(self, product_id: ProductId, product_name: str):
        target_order_line_id = None

        for order_line_id, ol in self.order_lines.items():
            if ol.product_id == product_id:
                target_order_line_id = order_line_id
                break

        if target_order_line_id is None:
            raise ValueError(f"No order line found with product_id {product_id}")

        self.order_lines[target_order_line_id].product_name = product_name

class OrderRepository(Protocol):
    def get_by_id(self, id: OrderId) -> Order:
        ...

    def save(self, order: Order):
        ...

    def list_by_product_id(self, product_id: ProductId) -> list[Order]:
        ...