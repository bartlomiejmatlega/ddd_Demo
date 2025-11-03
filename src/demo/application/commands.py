from pydantic import BaseModel
from demo.domain.product import ProductSku
from demo.domain.order import OrderLine, Money, OrderId, OrderLineId

class CreateProductCommand(BaseModel):
    sku: ProductSku
    name: str

class UpdateProductCommand(BaseModel):
    sku: str  # Przyjmujemy string, konwertujemy na ProductSku w handler'ze
    name: str


class CreateOrderCommand(BaseModel):
    order_lines: dict[OrderLineId, OrderLine]
    shipping_price: Money

class AddOrderLineCommand(BaseModel):
    order_id: OrderId
    product_sku: ProductSku
    quantity: int
    unit_price: Money