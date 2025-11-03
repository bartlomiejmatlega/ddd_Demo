from uuid import UUID
from dataclasses import dataclass
from demo.domain.common import AggregateRoot, Event
from typing import Protocol
from datetime import datetime
# Value Objects

@dataclass(frozen=True)
class ProductId:
    value: UUID

@dataclass(frozen=True)
class ProductSku:
    value: str

# Events

@dataclass
class ProductUpdatedEvent(Event):
    sku: ProductSku
    name: str

# Entites

@dataclass
class Product(AggregateRoot):
    id: ProductId
    sku: ProductSku
    name: str

    def update_name(self, name: str):
        self.name = name
        self.add_event(ProductUpdatedEvent(
            occurred_at=datetime.now(),
            sku=self.sku,
            name=name
        ))


class ProductRepository(Protocol):
    def get_by_sku(self, sku: ProductSku) -> Product:
        ...

    def save(self, product: Product):
        ...

    def list(self, limit: int, offset: int) -> list[Product]:
        ...